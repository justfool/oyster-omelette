"""本機 WebSocket：多個 terminal Client 連同一局 GameServer。"""

from __future__ import annotations

import json
import socket
import threading

from websockets.sync.client import connect
from websockets.sync.server import serve

from oyster_omelette.session import GameServer, Intent, Result, View

DEFAULT_PORT = 9473
_MAX_MESSAGE = 4 * 1024 * 1024


def _normalize_url(url: str) -> str:
    if url.startswith("ws://") or url.startswith("wss://"):
        return url
    return f"ws://{url}"


class LocalWsServer:
    """在背景執行緒聽 127.0.0.1，把 JSON 訊息轉成 GameServer.apply／view_for。"""

    def __init__(
        self,
        game_server: GameServer,
        *,
        host: str = "127.0.0.1",
        port: int = DEFAULT_PORT,
        reserved: set[str] | None = None,
    ) -> None:
        self.game_server = game_server
        self.host = host
        self.port = port
        self._reserved = set(reserved or [])
        self._taken: set[str] = set(self._reserved)
        self._seats_lock = threading.Lock()
        self._ready = threading.Event()
        self._thread: threading.Thread | None = None
        self._ws_server = None
        self._error: str | None = None

    @property
    def url(self) -> str:
        return f"ws://{self.host}:{self.port}"

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name="oyster-ws", daemon=True)
        self._thread.start()
        if not self._ready.wait(timeout=5):
            raise RuntimeError("WebSocket 伺服器沒起來")
        if self._error:
            raise RuntimeError(self._error)

    def close(self) -> None:
        server = self._ws_server
        if server is not None:
            server.shutdown()
        if self._thread is not None:
            self._thread.join(timeout=3)

    def _run(self) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind((self.host, self.port))
            sock.listen()
            self.port = sock.getsockname()[1]
            with serve(self._handle, sock=sock, max_size=_MAX_MESSAGE) as server:
                self._ws_server = server
                self._ready.set()
                server.serve_forever()
        except Exception as exc:
            self._error = str(exc)
            self._ready.set()
        finally:
            try:
                sock.close()
            except OSError:
                pass

    def _handle(self, websocket) -> None:
        seat: str | None = None
        try:
            first = json.loads(websocket.recv())
            if first.get("type") != "hello":
                websocket.send(json.dumps({"type": "error", "error_code": "need_hello"}))
                return
            seat, err = self._claim(first.get("seat"))
            if err:
                websocket.send(json.dumps({"type": "error", "error_code": err}))
                return
            websocket.send(
                json.dumps(
                    {
                        "type": "hello_ok",
                        "seat": seat,
                        "player_count": len(self.game_server.engine.players),
                    }
                )
            )
            for raw in websocket:
                req = json.loads(raw)
                websocket.send(json.dumps(self._dispatch(req, seat), ensure_ascii=False))
        finally:
            if seat is not None:
                self._release(seat)

    def _claim(self, wanted) -> tuple[str | None, str | None]:
        n = len(self.game_server.engine.players)
        with self._seats_lock:
            if wanted is None or wanted == "":
                for index in range(n):
                    seat = str(index)
                    if seat not in self._taken:
                        self._taken.add(seat)
                        return seat, None
                return None, "table_full"
            seat = str(wanted)
            try:
                index = int(seat)
            except (TypeError, ValueError):
                return None, "unknown_player"
            if index < 0 or index >= n:
                return None, "unknown_player"
            if seat in self._taken:
                return None, "seat_taken"
            self._taken.add(seat)
            return seat, None

    def _release(self, seat: str) -> None:
        with self._seats_lock:
            if seat not in self._reserved:
                self._taken.discard(seat)

    def _dispatch(self, req: dict, seat: str) -> dict:
        kind = req.get("type")
        if kind == "ping":
            return {"type": "pong", "version": self.game_server.version}
        if kind == "view":
            view = self.game_server.view_for(seat, hide_secret=True)
            return {"type": "view", "view": view.to_dict()}
        if kind == "intent":
            data = dict(req.get("intent") or {})
            data["player_id"] = seat
            intent = Intent.from_dict(data)
            result = self.game_server.apply(intent)
            return {"type": "result", "result": result.to_dict()}
        return {"type": "error", "error_code": "unknown_message"}


class RemoteGameClient:
    """對遠端 GameServer 送 Intent、取 View。介面跟 in-process GameClient 一樣。"""

    def __init__(self, websocket, player_id: str) -> None:
        self._ws = websocket
        self.player_id = player_id
        self._req = 0
        self._last_version: int | None = None
        self._lock = threading.Lock()

    @classmethod
    def connect(cls, url: str, seat: str | None = None) -> RemoteGameClient:
        websocket = connect(_normalize_url(url), max_size=_MAX_MESSAGE, legacy=True)
        websocket.send(json.dumps({"type": "hello", "seat": seat}))
        reply = json.loads(websocket.recv())
        if reply.get("type") != "hello_ok":
            websocket.close()
            code = reply.get("error_code", "join_failed")
            raise ValueError(code)
        return cls(websocket, str(reply["seat"]))

    def submit(
        self,
        name: str,
        params: dict | None = None,
        *,
        expected_version: int | None = None,
    ) -> Result:
        self._req += 1
        intent = Intent(
            player_id=self.player_id,
            name=name,
            params=params or {},
            client_req_id=str(self._req),
            expected_version=expected_version,
        )
        reply = self._roundtrip({"type": "intent", "intent": intent.to_dict()})
        if reply.get("type") != "result":
            return Result(
                client_req_id=intent.client_req_id,
                ok=False,
                error_code=str(reply.get("error_code", "join_failed")),
                message=str(reply.get("error_code", "join_failed")),
            )
        result = Result.from_dict(reply["result"])
        if result.ok:
            self._last_version = result.version
        return result

    def view(self) -> View:
        reply = self._roundtrip({"type": "view"})
        if reply.get("type") != "view":
            raise RuntimeError(reply.get("error_code", "view_failed"))
        return View.from_dict(reply["view"])

    def close(self) -> None:
        self._ws.close()

    def _roundtrip(self, payload: dict) -> dict:
        with self._lock:
            self._ws.send(json.dumps(payload, ensure_ascii=False))
            return json.loads(self._ws.recv())
