"""A001 指定畜舍格：提交前驗證，拒絕時不扣工人、不占格、不動手牌。"""

import pytest

from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_one_pasture, enclose_shape
from oyster_omelette.picks import CardPicks


def _ready(round_cards: list[str] | None = None):
    game = Game.setup(2, round_cards=round_cards or ["meeting_place"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.minors_hand = ["A001"]
    return game, player


def _pasture_one_cell(game):
    enclose_one_pasture(game.players[0].farm)


def test_a001_stable_on_designated_one_cell_pasture():
    game, player = _ready()
    _pasture_one_cell(game)
    result = game.place_worker(
        0, "meeting_place", picks=CardPicks(minor="A001", stable_cell=(0, 1))
    )
    assert result.ok, result.error
    assert player.farm.cell(0, 1).stable
    assert "A001" not in player.minors_played
    assert player.minors_hand == []
    assert "A001" in game.players[1].minors_hand


def test_a001_out_of_range_cell_rejected_without_side_effects():
    """越界要在提交前擋下：舊程式會拋 IndexError（紅燈），修好後回 illegal_cell 且局面不變。"""
    game, player = _ready()
    _pasture_one_cell(game)
    try:
        result = game.place_worker(
            0, "meeting_place", picks=CardPicks(minor="A001", stable_cell=(98, 98))
        )
    except IndexError:
        pytest.fail("越界不該拋 IndexError，要在提交前回 illegal_cell")
    assert result == (False, "illegal_cell")
    assert player.unplaced_workers == 2
    assert game.space("meeting_place").occupant is None
    assert player.minors_hand == ["A001"]
    assert "A001" not in game.players[1].minors_hand
    assert game.space_plan is None
    assert game.effect_stable_cells == []
    assert player.farm.cell(0, 1).kind == CellKind.EMPTY


def test_a001_room_cell_rejected():
    game, player = _ready()
    _pasture_one_cell(game)
    result = game.place_worker(
        0, "meeting_place", picks=CardPicks(minor="A001", stable_cell=(0, 0))
    )
    assert result == (False, "illegal_cell")
    assert player.unplaced_workers == 2
    assert player.minors_hand == ["A001"]
    cell = player.farm.cell(0, 0)
    assert cell.kind == CellKind.WOOD_ROOM
    assert not cell.stable


def test_a001_two_cell_pasture_cell_rejected():
    game, player = _ready()
    enclose_shape(player.farm, {(0, 1), (0, 2)})
    result = game.place_worker(
        0, "meeting_place", picks=CardPicks(minor="A001", stable_cell=(0, 1))
    )
    assert result == (False, "illegal_cell")
    assert player.unplaced_workers == 2
    assert player.minors_hand == ["A001"]
    assert player.farm.cell(0, 1).kind == CellKind.EMPTY
