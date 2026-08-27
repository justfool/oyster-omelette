"""農場擴建明示方案：要蓋房還是馬廄一開始就決定，不夠材不能偷偷改蓋馬廄。

ExpandPicks.rooms／stables 是 None 時維持舊代打（房優先、剩材補馬廄）；
明示 True／False 就嚴格照做。
"""

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.farmyard import ROOM_KINDS, CellKind
from oyster_omelette.game import Game
from oyster_omelette.picks import ExpandPicks


def _expand_game() -> Game:
    game = Game.setup(1, round_cards=["farm_expansion", *DEFAULT_ROUND_CARDS])
    game.prepare_round()
    return game


def _stable_cells(game: Game) -> list[tuple[int, int]]:
    farm = game.players[0].farm
    return [
        (r, c)
        for r, row_cells in enumerate(farm.cells)
        for c, cell in enumerate(row_cells)
        if cell.stable
    ]


def test_rooms_that_cannot_be_paid_never_become_a_stable():
    """付不起房間又選了只蓋房：馬廄不該自己長出來。"""
    game = _expand_game()
    player = game.players[0]
    player.wood = 3
    player.reed = 0
    result = game.place_worker(
        0, "farm_expansion", target=(0, 2), picks=ExpandPicks(rooms=True, stables=False)
    )
    assert result.ok
    assert _stable_cells(game) == []
    assert player.farm.room_count() == 2


def test_continue_rooms_builds_no_stray_stable():
    """連蓋房到材料用完之後，剩 2 木也不自動補馬廄。"""
    game = _expand_game()
    player = game.players[0]
    player.wood = 7
    player.reed = 2
    result = game.place_worker(0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=False))
    assert result.ok
    assert _stable_cells(game) == []
    assert player.farm.room_count() == 3
    assert player.wood == 2


def test_marked_room_cells_are_built_exactly():
    """房間照空白鍵標記的格子蓋，材料夠也不連蓋下一間。"""
    game = _expand_game()
    player = game.players[0]
    player.wood = 15
    player.reed = 6
    result = game.place_worker(
        0,
        "farm_expansion",
        cells={(0, 1), (2, 0)},
        picks=ExpandPicks(rooms=True, stables=False, continue_expand=False),
    )
    assert result.ok
    assert player.farm.cell(0, 1).kind in ROOM_KINDS
    assert player.farm.cell(2, 0).kind in ROOM_KINDS
    assert player.farm.cell(0, 2).kind == CellKind.EMPTY
    assert player.farm.room_count() == 4
    assert player.wood == 5
    assert player.reed == 2


def test_marked_stable_cells_are_built_exactly():
    """馬廄照空白鍵標記的格子蓋，每間 2 木。"""
    game = _expand_game()
    player = game.players[0]
    player.wood = 6
    result = game.place_worker(
        0, "farm_expansion", cells={(0, 3), (2, 4)}, picks=ExpandPicks(rooms=False, stables=True)
    )
    assert result.ok
    assert sorted(_stable_cells(game)) == [(0, 3), (2, 4)]
    assert player.wood == 2
    assert player.farm.room_count() == 2


def test_room_and_marked_stables_in_one_action():
    """同一行動可以一間房加多間馬廄；沒連蓋就只蓋那一次房。"""
    game = _expand_game()
    player = game.players[0]
    player.wood = 20
    player.reed = 2
    result = game.place_worker(
        0,
        "farm_expansion",
        target=(0, 1),
        cells={(2, 1), (2, 4)},
        picks=ExpandPicks(rooms=True, stables=True),
    )
    assert result.ok
    assert sorted(_stable_cells(game)) == [(2, 1), (2, 4)]
    assert player.farm.room_count() == 3
    # 房 5 木＋馬廄 4 木＝9，剩 11
    assert player.wood == 11


def test_stable_cells_must_be_empty_ground():
    """標記到房子或已放馬廄的格子要被擋下。"""
    game = _expand_game()
    result = game.place_worker(
        0, "farm_expansion", cells={(0, 0)}, picks=ExpandPicks(rooms=False, stables=True)
    )
    assert not result.ok
