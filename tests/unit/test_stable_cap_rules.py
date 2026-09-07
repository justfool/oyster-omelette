"""畜舍上限 4：多格指定也要停，明示格子必須蓋在那格。"""

from oyster_omelette.farmyard import build_one_stable
from oyster_omelette.game import Game
from oyster_omelette.picks import ExpandPicks


def _cap_game() -> Game:
    game = Game.setup(1, round_cards=["farm_expansion"] + ["fences"] * 13)
    game.prepare_round()
    return game


def _stable_count(farm) -> int:
    return sum(1 for row in farm.cells for cell in row if cell.stable)


def test_five_marked_stables_stop_at_four():
    game = _cap_game()
    player = game.players[0]
    player.wood = 10
    result = game.place_worker(
        0,
        "farm_expansion",
        cells={(0, 1), (0, 2), (0, 3), (0, 4), (1, 1)},
        picks=ExpandPicks(rooms=False, stables=True),
    )
    assert result.ok
    assert _stable_count(player.farm) == 4
    assert not player.farm.cell(1, 1).stable
    assert player.wood == 2


def test_stable_only_target_builds_that_cell():
    game = _cap_game()
    player = game.players[0]
    player.wood = 2
    result = game.place_worker(
        0,
        "farm_expansion",
        target=(2, 4),
        picks=ExpandPicks(rooms=False, stables=True, continue_expand=False),
    )
    assert result.ok
    assert player.farm.cell(2, 4).stable
    assert not player.farm.cell(0, 1).stable


def test_fourth_stables_already_built_rejects_another():
    game = _cap_game()
    player = game.players[0]
    for _ in range(4):
        assert build_one_stable(player.farm)
    wood_before = player.wood
    result = game.place_worker(
        0,
        "farm_expansion",
        target=(2, 4),
        picks=ExpandPicks(rooms=False, stables=True, continue_expand=False),
    )
    assert not result.ok
    assert result.error == "cannot_build_room"
    assert player.wood == wood_before
    assert player.unplaced_workers == 2


def test_three_stables_two_marks_only_builds_one_more():
    game = _cap_game()
    player = game.players[0]
    for _ in range(3):
        assert build_one_stable(player.farm)
    player.wood = 4
    result = game.place_worker(
        0,
        "farm_expansion",
        cells={(0, 4), (1, 1)},
        picks=ExpandPicks(rooms=False, stables=True),
    )
    assert result.ok
    assert _stable_count(player.farm) == 4
    assert player.farm.cell(0, 4).stable
    assert not player.farm.cell(1, 1).stable
    assert player.wood == 2


def test_can_place_stable_on_pasture_but_not_after_four():
    from oyster_omelette.farmyard import can_place_stable, starting_farmyard
    from oyster_omelette.pastures import enclose_one_pasture

    farm = starting_farmyard()
    enclose_one_pasture(farm)
    assert can_place_stable(farm, 0, 1)
    for _ in range(4):
        assert build_one_stable(farm)
    assert not can_place_stable(farm, 2, 4)
