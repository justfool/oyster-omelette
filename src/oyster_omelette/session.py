"""同 process 的熱座 Session：Client 送 Intent，只有 Server 改引擎。"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, fields, is_dataclass

from oyster_omelette.game import Game, PlaceResult
from oyster_omelette.harvest import FeedPlan
from oyster_omelette.majors import CraftPlan
from oyster_omelette.picks import (
    CardPicks,
    CookPicks,
    ExpandPicks,
    FencePicks,
    FieldPicks,
    MarketPicks,
)

PICK_TYPES = {
    "CardPicks": CardPicks,
    "FieldPicks": FieldPicks,
    "FencePicks": FencePicks,
    "ExpandPicks": ExpandPicks,
    "MarketPicks": MarketPicks,
    "CookPicks": CookPicks,
}

_INTENT_NAMES = frozenset(
    {
        "place_worker",
        "prepare_round",
        "return_home",
        "harvest",
        "set_god_mode",
    }
)


def jsonable(value):
    """把 Intent.params 收成可變 JSON 的 dict／list。"""
    if isinstance(value, dict):
        return {str(key): jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(item) for item in value]
    if isinstance(value, set):
        return [jsonable(item) for item in value]
    if is_dataclass(value) and not isinstance(value, type):
        data = {field.name: jsonable(getattr(value, field.name)) for field in fields(value)}
        data["_type"] = type(value).__name__
        return data
    return value


@dataclass
class Intent:
    player_id: str
    name: str
    params: dict
    client_req_id: str
    expected_version: int | None = None

    def to_dict(self) -> dict:
        return {
            "player_id": self.player_id,
            "name": self.name,
            "params": jsonable(self.params),
            "client_req_id": self.client_req_id,
            "expected_version": self.expected_version,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Intent:
        return cls(
            player_id=data["player_id"],
            name=data["name"],
            params=dict(data.get("params") or {}),
            client_req_id=data["client_req_id"],
            expected_version=data.get("expected_version"),
        )


@dataclass
class Result:
    client_req_id: str
    ok: bool
    error_code: str = ""
    message: str = ""
    version: int = 0

    def to_dict(self) -> dict:
        return {
            "client_req_id": self.client_req_id,
            "ok": self.ok,
            "error_code": self.error_code,
            "message": self.message,
            "version": self.version,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Result:
        return cls(
            client_req_id=data["client_req_id"],
            ok=data["ok"],
            error_code=data.get("error_code", ""),
            message=data.get("message", ""),
            version=data.get("version", 0),
        )


@dataclass
class View:
    player_id: str
    version: int
    current_player_id: str | None
    game: Game | None = None
    players: list[dict] | None = None

    def to_dict(self) -> dict:
        rows = self.players
        if rows is None and self.game is not None:
            rows = [_player_public(player) for player in self.game.players]
        return {
            "player_id": self.player_id,
            "version": self.version,
            "current_player_id": self.current_player_id,
            "players": rows or [],
        }

    @classmethod
    def from_dict(cls, data: dict) -> View:
        return cls(
            player_id=data["player_id"],
            version=data["version"],
            current_player_id=data.get("current_player_id"),
            players=list(data.get("players") or []),
        )


def _player_public(player) -> dict:
    return {
        "occupations_hand": list(player.occupations_hand),
        "minors_hand": list(player.minors_hand),
        "occupations_played": list(player.occupations_played),
        "minors_played": list(player.minors_played),
        "food": player.food,
        "wood": player.wood,
        "clay": player.clay,
        "reed": player.reed,
        "stone": player.stone,
        "grain": player.grain,
        "vegetable": player.vegetable,
    }


def decode_target(value) -> tuple[int, int] | None:
    if value is None:
        return None
    return (int(value[0]), int(value[1]))


def decode_cells(value) -> set[tuple[int, int]] | None:
    if value is None:
        return None
    return {(int(row), int(col)) for row, col in value}


def decode_picks(value):
    if value is None or value == {}:
        return None
    if is_dataclass(value) and not isinstance(value, type):
        return value
    type_name = value.get("_type")
    if type_name not in PICK_TYPES:
        return None
    cls = PICK_TYPES[type_name]
    kwargs = {}
    for name in cls.__dataclass_fields__:
        if name not in value:
            continue
        item = value[name]
        if name in {"plow_cell", "place_cell"} and item is not None:
            item = (int(item[0]), int(item[1]))
        elif name == "sow_plants" and item is not None:
            item = [(int(row), int(col), crop) for row, col, crop in item]
        kwargs[name] = item
    return cls(**kwargs)


def decode_feed_plans(value) -> dict:
    if not value:
        return {}
    plans = {}
    for key, item in value.items():
        if isinstance(item, FeedPlan):
            plans[int(key)] = item
        else:
            plans[int(key)] = FeedPlan(
                **{name: item[name] for name in FeedPlan.__dataclass_fields__ if name in item}
            )
    return plans


def decode_craft_plans(value) -> dict:
    if not value:
        return {}
    plans = {}
    for key, item in value.items():
        if isinstance(item, CraftPlan):
            plans[int(key)] = item
        else:
            plans[int(key)] = CraftPlan(
                **{name: item[name] for name in CraftPlan.__dataclass_fields__ if name in item}
            )
    return plans


class GameServer:
    """包住現有 Game。只有這裡可以呼叫會改狀態的引擎 API。"""

    def __init__(self, game: Game) -> None:
        self.engine = game
        self.version = 0

    def current_player_id(self) -> str | None:
        turn = self.engine.whose_turn()
        return None if turn is None else str(turn)

    def view_for(self, player_id: str) -> View:
        snapshot = deepcopy(self.engine)
        if not snapshot.god_mode:
            try:
                viewer = int(player_id)
            except (TypeError, ValueError):
                viewer = -1
            for index, player in enumerate(snapshot.players):
                if index != viewer:
                    player.occupations_hand = []
                    player.minors_hand = []
        current = snapshot.whose_turn()
        return View(
            player_id=player_id,
            version=self.version,
            current_player_id=None if current is None else str(current),
            game=snapshot,
            players=[_player_public(player) for player in snapshot.players],
        )

    def apply(self, intent: Intent) -> Result:
        if intent.expected_version is not None and intent.expected_version != self.version:
            return self._result(intent, False, "stale_version")
        if intent.name not in _INTENT_NAMES:
            return self._result(intent, False, "unknown_intent")
        seat = self._seat(intent.player_id)
        if seat is None:
            return self._result(intent, False, "unknown_player")

        if intent.name == "place_worker":
            placed = self._place_worker(seat, intent)
            return self._finish(intent, placed)
        if intent.name == "prepare_round":
            return self._finish(intent, self._prepare_round(intent))
        if intent.name == "return_home":
            return self._finish(intent, self._return_home(intent))
        if intent.name == "harvest":
            return self._finish(intent, self._harvest(intent))
        if intent.name == "set_god_mode":
            self.engine.god_mode = bool(intent.params.get("enabled"))
            return self._finish(intent, PlaceResult(ok=True))
        return self._result(intent, False, "unknown_intent")

    def _seat(self, player_id: str) -> int | None:
        try:
            index = int(player_id)
        except (TypeError, ValueError):
            return None
        if index < 0 or index >= len(self.engine.players):
            return None
        return index

    def _place_worker(self, seat: int, intent: Intent) -> PlaceResult:
        space_id = intent.params.get("space_id")
        if not space_id:
            return PlaceResult(ok=False, error="unknown_space")
        self._load_skip_and_prefer(intent, seat)
        result = self.engine.place_worker(
            seat,
            space_id,
            target=decode_target(intent.params.get("target")),
            cells=decode_cells(intent.params.get("cells")),
            picks=decode_picks(intent.params.get("picks")),
        )
        self.engine.skip_cards.clear()
        return result

    def _prepare_round(self, intent: Intent) -> PlaceResult:
        if self.engine.work_phase and not self.engine.god_mode:
            return PlaceResult(ok=False, error="not_work_phase")
        if self.engine.round >= 14 and not self.engine.god_mode:
            return PlaceResult(ok=False, error="game_over")
        self._load_skip_and_prefer(intent, None)
        self.engine.prepare_round()
        self.engine.skip_cards.clear()
        return PlaceResult(ok=True)

    def _return_home(self, intent: Intent) -> PlaceResult:
        self._load_skip_and_prefer(intent, None)
        force = bool(self.engine.god_mode or intent.params.get("force"))
        result = self.engine.return_home(force=force)
        self.engine.skip_cards.clear()
        return result

    def _harvest(self, intent: Intent) -> PlaceResult:
        if self.engine.harvested and not self.engine.god_mode:
            return PlaceResult(ok=False, error="already_harvested")
        self._load_skip_and_prefer(intent, None)
        self.engine.feed_plans = decode_feed_plans(intent.params.get("feed_plans"))
        self.engine.craft_plans = decode_craft_plans(intent.params.get("craft_plans"))
        prefers = intent.params.get("breed_prefers") or {}
        self.engine.breed_prefers = {int(key): value for key, value in prefers.items()}
        self.engine.harvest()
        self.engine.skip_cards.clear()
        return PlaceResult(ok=True)

    def _load_skip_and_prefer(self, intent: Intent, seat: int | None) -> None:
        skip = intent.params.get("skip_cards") or []
        self.engine.skip_cards = set(skip)
        if "prefer_vegetable" not in intent.params:
            return
        veg = bool(intent.params["prefer_vegetable"])
        if seat is not None:
            self.engine.players[seat].prefer_vegetable = veg
            return
        for player in self.engine.players:
            if "B114" in player.occupations_played:
                player.prefer_vegetable = veg

    def _finish(self, intent: Intent, placed: PlaceResult) -> Result:
        if not placed.ok:
            return self._result(intent, False, placed.error)
        self.version += 1
        return self._result(intent, True, "")

    def _result(self, intent: Intent, ok: bool, error_code: str) -> Result:
        return Result(
            client_req_id=intent.client_req_id,
            ok=ok,
            error_code=error_code,
            message=error_code,
            version=self.version,
        )


class GameClient:
    def __init__(self, server: GameServer, player_id: str) -> None:
        self.server = server
        self.player_id = player_id
        self._req = 0
        self._last_version: int | None = None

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
        result = self.server.apply(intent)
        if result.ok:
            self._last_version = result.version
        return result

    def view(self) -> View:
        return self.server.view_for(self.player_id)
