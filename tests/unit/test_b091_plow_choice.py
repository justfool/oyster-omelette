"""B091 耕地助手：日工犁田可自選格；不傳 picks 維持自動。"""

from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game
from oyster_omelette.picks import FieldPicks, MarketPicks


def _ready(played=None):
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player._game = game
    if played:
        player.occupations_played = list(played)
    return game, player


def test_no_picks_still_plows_first_legal():
    """不傳 picks 時維持自動：耕第一塊合法空地（第 1 列第 2 格）。"""
    game, player = _ready(played=["B091"])
    result = game.place_worker(0, "day_laborer")
    assert result.ok
    assert player.farm.cell(0, 1).kind == CellKind.FIELD


def test_picked_cell_gets_plowed():
    """指定格就耕那一格，其他空地不動，食物照拿。"""
    game, player = _ready(played=["B091"])
    result = game.place_worker(0, "day_laborer", picks=FieldPicks(plow_cell=(2, 3)))
    assert result.ok
    assert player.farm.cell(2, 3).kind == CellKind.FIELD
    assert player.farm.cell(0, 1).kind == CellKind.EMPTY
    assert player.food == 4


def test_illegal_cell_rejected():
    """指定木屋格要被拒：回 illegal_cell，工人不放出去、也不犁田。"""
    game, player = _ready(played=["B091"])
    result = game.place_worker(0, "day_laborer", picks=FieldPicks(plow_cell=(1, 0)))
    assert not result.ok
    assert result.error == "illegal_cell"
    assert game.space("day_laborer").occupant is None
    assert player.unplaced_workers == 2
    assert player.farm.cell(1, 0).kind == CellKind.WOOD_ROOM


def test_plow_false_skips_field_and_still_takes_food():
    game, player = _ready(played=["B091"])
    food = player.food
    result = game.place_worker(0, "day_laborer", picks=FieldPicks(plow=False))
    assert result.ok
    assert player.farm.field_count() == 0
    assert player.food == food + 2
    assert game.space("day_laborer").occupant == 0


def test_wrong_picks_family_rejected():
    """日工不是資源市場格：帶 MarketPicks 回 wrong_picks。"""
    game, _player = _ready(played=["B091"])
    result = game.place_worker(0, "day_laborer", picks=MarketPicks(market="stone"))
    assert not result.ok
    assert result.error == "wrong_picks"
