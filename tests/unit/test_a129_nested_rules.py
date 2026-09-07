"""A129 巢狀 resolve_space 不得清掉外層建設計數。"""

from oyster_omelette.game import Game
from oyster_omelette.picks import ExpandPicks


def _ready(played=None):
    game = Game.setup(1, round_cards=["farm_expansion"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.wood = 7
    player.reed = 2
    if played:
        player.occupations_played = list(played)
    return game, player


def _expand_room_and_stable(game):
    return game.place_worker(0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=True))


def _stable_count(player) -> int:
    return sum(1 for row in player.farm.cells for cell in row if cell.stable)


def test_a167_alone_gives_sheep_for_room_and_stable():
    game, player = _ready(played=["A167"])
    assert _expand_room_and_stable(game).ok
    assert player.sheep == 1


def test_a129_before_a167_still_gives_sheep_and_grain():
    game, player = _ready(played=["A129", "A167"])
    assert _expand_room_and_stable(game).ok
    assert player.sheep == 1
    assert player.grain == 1
    assert player.farm.room_count() == 3
    assert _stable_count(player) == 1


def test_a167_before_a129_also_gives_sheep_and_grain():
    game, player = _ready(played=["A167", "A129"])
    assert _expand_room_and_stable(game).ok
    assert player.sheep == 1
    assert player.grain == 1


def test_nested_resolve_restores_outer_counts_and_clears_plan(monkeypatch):
    from oyster_omelette import effects

    seen = []
    orig = effects.AFTER_SPACE["A167"]

    def wrapped(game, player, space_id):
        seen.append(
            (
                space_id,
                game.space_plan,
                player.built_rooms_this_action,
                player.built_stables_this_action,
            )
        )
        orig(game, player, space_id)

    monkeypatch.setitem(effects.AFTER_SPACE, "A167", wrapped)
    game, player = _ready(played=["A129", "A167"])
    assert _expand_room_and_stable(game).ok
    farm_calls = [row for row in seen if row[0] == "farm_expansion"]
    assert farm_calls
    _space_id, plan, rooms, stables = farm_calls[0]
    assert plan is not None
    assert rooms == 1
    assert stables == 1
    assert player.sheep == 1
    assert game.space_plan is None
    assert game.acting_space_id == ""
