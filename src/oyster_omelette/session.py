"""同 process 的熱座 Session：Client 送 Intent，只有 Server 改引擎。"""

from __future__ import annotations

import threading
from copy import deepcopy
from dataclasses import dataclass, fields, is_dataclass

from oyster_omelette.board import ActionSpace, Board
from oyster_omelette.farmyard import Cell, CellKind, Farmyard
from oyster_omelette.game import Game, PlaceResult, Player
from oyster_omelette.game_log import LogEntry
from oyster_omelette.harvest import FeedPlan, normal_harvest_error, normal_prepare_error
from oyster_omelette.majors import CraftPlan
from oyster_omelette.pastures import FenceMap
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
        "harvest_choice",
        "set_god_mode",
        "use_card",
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


def _cell_to_dict(cell: Cell) -> dict:
    return {
        "kind": cell.kind.value,
        "people": cell.people,
        "crop": cell.crop,
        "crop_count": cell.crop_count,
        "stable": cell.stable,
        "animal": cell.animal,
        "animal_count": cell.animal_count,
        "under_veg": cell.under_veg,
    }


def _cell_from_dict(data: dict) -> Cell:
    return Cell(
        kind=CellKind(data["kind"]),
        people=int(data.get("people", 0)),
        crop=data.get("crop"),
        crop_count=int(data.get("crop_count", 0)),
        stable=bool(data.get("stable", False)),
        animal=data.get("animal"),
        animal_count=int(data.get("animal_count", 0)),
        under_veg=int(data.get("under_veg", 0)),
    )


def _farm_to_dict(farm: Farmyard) -> dict:
    fences = farm.fences
    return {
        "cells": [[_cell_to_dict(cell) for cell in row] for row in farm.cells],
        "fences": {
            "horizontal": [list(row) for row in fences.horizontal],
            "vertical": [list(row) for row in fences.vertical],
            "spent": int(getattr(fences, "spent", 0)),
        },
    }


def _farm_from_dict(data: dict) -> Farmyard:
    fences_data = data.get("fences") or {}
    fences = FenceMap(
        horizontal=[list(row) for row in fences_data.get("horizontal", [])],
        vertical=[list(row) for row in fences_data.get("vertical", [])],
        spent=int(fences_data.get("spent", 0)),
    )
    if not fences.horizontal:
        fences = FenceMap()
    cells = [[_cell_from_dict(cell) for cell in row] for row in data["cells"]]
    return Farmyard(cells=cells, fences=fences)


def _player_to_dict(player: Player) -> dict:
    data = {}
    for item in fields(Player):
        if item.name in {"farm", "_game"}:
            continue
        value = getattr(player, item.name)
        if isinstance(value, set):
            data[item.name] = sorted(value, key=str)
        else:
            data[item.name] = jsonable(value)
    data["farm"] = _farm_to_dict(player.farm)
    data["second_space_this_round"] = getattr(player, "second_space_this_round", "")
    return data


def _player_from_dict(data: dict) -> Player:
    player = Player(
        farm=_farm_from_dict(data["farm"]),
        food=int(data.get("food", 0)),
        is_start_player=bool(data.get("is_start_player", False)),
    )
    for item in fields(Player):
        if item.name in {"farm", "_game", "food", "is_start_player"}:
            continue
        if item.name not in data:
            continue
        value = data[item.name]
        if item.name in {"flags", "accum_types_this_phase"}:
            value = set(value)
        setattr(player, item.name, value)
    player.second_space_this_round = data.get("second_space_this_round", "")
    return player


def _board_to_dict(board: Board) -> dict:
    spaces = {}
    for space_id, space in board.spaces.items():
        spaces[space_id] = {
            "id": space.id,
            "resource": space.resource,
            "replenish_amount": space.replenish_amount,
            "accumulated": space.accumulated,
            "occupant": space.occupant,
            "shared_occupant": space.shared_occupant,
        }
    return {
        "spaces": spaces,
        "revealed_round_cards": list(board.revealed_round_cards),
    }


def _board_from_dict(data: dict) -> Board:
    spaces = {}
    for space_id, row in data.get("spaces", {}).items():
        spaces[space_id] = ActionSpace(
            id=row.get("id", space_id),
            resource=row.get("resource"),
            replenish_amount=int(row.get("replenish_amount", 0)),
            accumulated=int(row.get("accumulated", 0)),
            occupant=row.get("occupant"),
            shared_occupant=row.get("shared_occupant"),
        )
    return Board(
        spaces=spaces,
        revealed_round_cards=list(data.get("revealed_round_cards") or []),
    )


def game_to_dict(game: Game) -> dict:
    """完整局面，給 View 過網線後在 Client 重建。"""
    return {
        "players": [_player_to_dict(player) for player in game.players],
        "board": _board_to_dict(game.board),
        "round": game.round,
        "remaining_round_cards": list(game.remaining_round_cards),
        "current_player_index": game.current_player_index,
        "work_phase": game.work_phase,
        "harvested": game.harvested,
        "harvest_ready": sorted(game.harvest_ready),
        "solo": game.solo,
        "god_mode": game.god_mode,
        "player_count": game.player_count,
        "major_supply": list(game.major_supply),
        "last_harvest_round": game.last_harvest_round,
        "skip_cards": sorted(game.skip_cards),
        "log": [{"player_index": entry.player_index, "text": entry.text} for entry in game.log],
        "_turn_from": game._turn_from,
        "stone_space_appeared": bool(getattr(game, "stone_space_appeared", False)),
        "reed_was_stocked": bool(getattr(game, "reed_was_stocked", False)),
        "first_non_accum": getattr(game, "first_non_accum", ""),
    }


def game_from_dict(data: dict) -> Game:
    players = [_player_from_dict(row) for row in data["players"]]
    game = Game(
        players=players,
        board=_board_from_dict(data["board"]),
        round=int(data.get("round", 0)),
        remaining_round_cards=list(data.get("remaining_round_cards") or []),
        current_player_index=data.get("current_player_index"),
        work_phase=bool(data.get("work_phase", False)),
        harvested=bool(data.get("harvested", False)),
        harvest_ready=set(data.get("harvest_ready") or []),
        solo=bool(data.get("solo", False)),
        god_mode=bool(data.get("god_mode", False)),
        player_count=int(data.get("player_count", len(players))),
        major_supply=list(data.get("major_supply") or []),
        last_harvest_round=int(data.get("last_harvest_round", 0)),
        skip_cards=set(data.get("skip_cards") or []),
        log=[
            LogEntry(int(entry["player_index"]), entry["text"]) for entry in data.get("log") or []
        ],
        _turn_from=int(data.get("_turn_from", 0)),
    )
    game.stone_space_appeared = bool(data.get("stone_space_appeared", False))
    game.reed_was_stocked = bool(data.get("reed_was_stocked", False))
    game.first_non_accum = data.get("first_non_accum", "")
    for player in players:
        player._game = game
    return game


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
            "game": game_to_dict(self.game) if self.game is not None else None,
        }

    @classmethod
    def from_dict(cls, data: dict) -> View:
        blob = data.get("game")
        return cls(
            player_id=data["player_id"],
            version=data["version"],
            current_player_id=data.get("current_player_id"),
            game=game_from_dict(blob) if blob else None,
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
        elif name == "plow_cells" and item is not None:
            item = [(int(row), int(col)) for row, col in item]
        elif name == "stable_cell" and item is not None:
            item = (int(item[0]), int(item[1]))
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


def b114_crop_prefer(player) -> bool:
    return True


CROP_PREFER_CARDS = {
    "B114": b114_crop_prefer,
}


def _applies_crop_prefer(player) -> bool:
    for card_id in CROP_PREFER_CARDS:
        if card_id in player.occupations_played:
            if CROP_PREFER_CARDS[card_id](player):
                return True
    return False


class GameServer:
    """包住現有 Game。只有這裡可以呼叫會改狀態的引擎 API。"""

    def __init__(self, game: Game) -> None:
        self.engine = game
        self.version = 0
        self._lock = threading.Lock()

    def current_player_id(self) -> str | None:
        turn = self.engine.whose_turn()
        return None if turn is None else str(turn)

    def view_for(self, player_id: str, *, hide_secret: bool | None = None) -> View:
        with self._lock:
            snapshot = deepcopy(self.engine)
            hide = (not snapshot.god_mode) if hide_secret is None else hide_secret
            if hide:
                try:
                    viewer = int(player_id)
                except (TypeError, ValueError):
                    viewer = -1
                for index, player in enumerate(snapshot.players):
                    if index != viewer:
                        player.occupations_hand = []
                        player.minors_hand = []
                snapshot.remaining_round_cards = [""] * len(snapshot.remaining_round_cards)
            current = snapshot.whose_turn()
            return View(
                player_id=player_id,
                version=self.version,
                current_player_id=None if current is None else str(current),
                game=snapshot,
                players=[_player_public(player) for player in snapshot.players],
            )

    def apply(self, intent: Intent) -> Result:
        with self._lock:
            return self._apply_unlocked(intent)

    def _apply_unlocked(self, intent: Intent) -> Result:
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
        if intent.name == "harvest_choice":
            return self._finish(intent, self._harvest_choice(seat, intent))
        if intent.name == "set_god_mode":
            self.engine.god_mode = bool(intent.params.get("enabled"))
            return self._finish(intent, PlaceResult(ok=True))
        if intent.name == "use_card":
            return self._finish(intent, self._use_card(seat, intent))
        return self._result(intent, False, "unknown_intent")

    def _use_card(self, seat: int, intent: Intent) -> PlaceResult:
        card_id = str(intent.params.get("card_id") or "")
        want = intent.params.get("want")
        source = intent.params.get("source")
        dest = intent.params.get("dest")
        if source is not None:
            source = (int(source[0]), int(source[1]))
        if dest is not None:
            dest = (int(dest[0]), int(dest[1]))
        return self.engine.use_card(seat, card_id, want=want, source=source, dest=dest)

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
        if not self.engine.god_mode:
            blocked = normal_prepare_error(self.engine)
            if blocked:
                return PlaceResult(ok=False, error=blocked)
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

    def _harvest_choice(self, seat: int, intent: Intent) -> PlaceResult:
        feed = intent.params.get("feed_plan")
        if isinstance(feed, dict):
            feed = FeedPlan(
                **{name: feed[name] for name in FeedPlan.__dataclass_fields__ if name in feed}
            )
        craft = intent.params.get("craft_plan")
        if isinstance(craft, dict):
            craft = CraftPlan(
                **{name: craft[name] for name in CraftPlan.__dataclass_fields__ if name in craft}
            )
        breed = intent.params.get("breed_prefer")
        self._load_skip_and_prefer(intent, None)
        self.engine.skip_plans[seat] = set(self.engine.skip_cards)
        result = self.engine.declare_harvest(seat, feed=feed, craft=craft, breed=breed)
        self.engine.skip_cards.clear()
        return result

    def _harvest(self, intent: Intent) -> PlaceResult:
        if not self.engine.god_mode:
            blocked = normal_harvest_error(self.engine)
            if blocked:
                return PlaceResult(ok=False, error=blocked)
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
        plow = intent.params.get("plow_cells") or []
        self.engine.effect_plow_cells = [(int(row), int(col)) for row, col in plow]
        stables = intent.params.get("stable_cells") or []
        self.engine.effect_stable_cells = [(int(row), int(col)) for row, col in stables]
        self.engine.effect_occupations = list(intent.params.get("occupations") or [])
        self.engine.effect_major = str(intent.params.get("effect_major") or "")
        self.engine.effect_minor = str(intent.params.get("effect_minor") or "")
        self.engine.effect_build = str(intent.params.get("effect_build") or "")
        build_cell = intent.params.get("effect_build_cell")
        if build_cell:
            self.engine.effect_build_cell = (int(build_cell[0]), int(build_cell[1]))
        else:
            self.engine.effect_build_cell = None
        if "effect_bake_grain" in intent.params and intent.params["effect_bake_grain"] is not None:
            self.engine.effect_bake_grain = int(intent.params["effect_bake_grain"])
        else:
            self.engine.effect_bake_grain = None
        self.engine.effect_space = str(intent.params.get("effect_space") or "")
        if "prefer_vegetable" not in intent.params:
            return
        veg = bool(intent.params["prefer_vegetable"])
        if seat is not None:
            self.engine.players[seat].prefer_vegetable = veg
            return
        for player in self.engine.players:
            if _applies_crop_prefer(player):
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
