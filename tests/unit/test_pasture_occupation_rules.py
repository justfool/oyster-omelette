"""牧場格不能改成田或房間；牧場裡仍可蓋畜舍。"""

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.farmyard import (
    CellKind,
    can_place_field,
    can_place_room,
    first_legal_field,
    first_legal_room,
    starting_farmyard,
)
from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_one_pasture, pasture_cells, pasture_count
from oyster_omelette.picks import ExpandPicks


def _pasture_farm():
    farm = starting_farmyard()
    enclose_one_pasture(farm)
    return farm


def test_cannot_plow_field_on_pasture_cell():
    """圍好牧場後，同格不能再犁成田；沒圍的空地照樣可以。"""
    farm = _pasture_farm()
    assert (0, 1) in pasture_cells(farm)
    assert not can_place_field(farm, 0, 1)
    assert can_place_field(farm, 0, 3)


def test_cannot_build_room_on_pasture_cell():
    """貼房的牧場格不能蓋房；沒牧場時第一間房本來就蓋在那格。"""
    plain = starting_farmyard()
    assert first_legal_room(plain) == (0, 1)
    farm = _pasture_farm()
    assert not can_place_room(farm, 0, 1)
    assert can_place_room(farm, 1, 1)


def test_first_legal_skips_pasture():
    farm = _pasture_farm()
    assert first_legal_field(farm) == (0, 2)
    assert first_legal_room(farm) == (1, 1)


def test_farmland_target_on_pasture_is_rejected():
    """指定耕在牧場格：拒絕、工人沒放出去、牧場與格子種類不變。"""
    game = Game.setup(1, round_cards=["farmland", *DEFAULT_ROUND_CARDS])
    game.prepare_round()
    player = game.players[0]
    enclose_one_pasture(player.farm)
    result = game.place_worker(0, "farmland", target=(0, 1))
    assert not result.ok
    assert "illegal_cell" in result.error
    assert player.unplaced_workers == 2
    assert pasture_count(player.farm) == 1
    assert player.farm.cell(0, 1).kind == CellKind.EMPTY


def test_farmland_without_target_plows_around_pasture():
    """不指定耕地：自動跳過牧場，犁在旁邊的空地。"""
    game = Game.setup(1, round_cards=["farmland", *DEFAULT_ROUND_CARDS])
    game.prepare_round()
    player = game.players[0]
    enclose_one_pasture(player.farm)
    result = game.place_worker(0, "farmland")
    assert result.ok
    assert player.farm.cell(0, 2).kind == CellKind.FIELD
    assert pasture_count(player.farm) == 1
    assert player.farm.cell(0, 1).kind == CellKind.EMPTY


def test_room_only_target_on_pasture_is_rejected():
    """指定只蓋房在牧場格：拒絕，不扣材也不佔工人。"""
    game = Game.setup(1, round_cards=["farm_expansion", *DEFAULT_ROUND_CARDS])
    game.prepare_round()
    player = game.players[0]
    player.wood = 5
    player.reed = 2
    enclose_one_pasture(player.farm)
    result = game.place_worker(
        0,
        "farm_expansion",
        target=(0, 1),
        picks=ExpandPicks(rooms=True, stables=False, continue_expand=False),
    )
    assert not result.ok
    assert "illegal_cell" in result.error
    assert player.unplaced_workers == 2
    assert player.wood == 5
    assert player.reed == 2
    assert player.farm.room_count() == 2
    assert pasture_count(player.farm) == 1
    assert player.farm.cell(0, 1).kind == CellKind.EMPTY


def test_stable_on_pasture_still_builds_without_picks():
    """舊代打的擴建不指定格：牧場裡照樣蓋畜舍。"""
    game = Game.setup(1, round_cards=["farm_expansion", *DEFAULT_ROUND_CARDS])
    game.prepare_round()
    player = game.players[0]
    player.wood = 2
    enclose_one_pasture(player.farm)
    result = game.place_worker(0, "farm_expansion")
    assert result.ok
    assert player.farm.cell(0, 1).stable
    from oyster_omelette.pastures import animal_capacity

    assert animal_capacity(player.farm) == 5
