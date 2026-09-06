"""卡效犁田／蓋廄：有指定格就用指定格。"""

from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_one_pasture
from oyster_omelette.picks import CardPicks


def _prep(**goods):
    game = Game.setup(2, round_cards=["fences"] * 14)
    game.prepare_round()
    player = game.players[0]
    player._game = game
    for key, value in goods.items():
        setattr(player, key, value)
    return game, player


def test_a020_plows_chosen_cells():
    game, player = _prep(grain=1)
    player.minors_hand = ["A020"]
    result = game.place_worker(
        0,
        "meeting_place",
        picks=CardPicks(minor="A020", plow_cells=[(0, 2), (0, 3)]),
    )
    assert result.ok, result.error
    assert player.farm.cell(0, 2).kind == CellKind.FIELD
    assert player.farm.cell(0, 3).kind == CellKind.FIELD
    assert player.farm.cell(0, 1).kind != CellKind.FIELD


def test_a001_stable_on_chosen_pasture_cell():
    game, player = _prep()
    enclose_one_pasture(player.farm)
    player.minors_hand = ["A001"]
    # 第一塊 1 格牧場通常在 (0,1) 附近；指定 (0,2) 若也是 1 格牧場。
    target = next(
        (row, col)
        for row in range(3)
        for col in range(5)
        if player.farm.cell(row, col).kind == CellKind.EMPTY
        and not player.farm.cell(row, col).stable
    )
    game.effect_stable_cells = [target]
    from oyster_omelette.cards import play_minor

    player.minors_hand = ["A001"]
    play_minor(player, "A001", game)
    assert player.farm.cell(*target).stable


def test_a091_plows_chosen_cell_after_forest():
    game, player = _prep(food=5)
    player.occupations_played = ["A091"]
    game.effect_plow_cells = [(0, 2)]
    assert game.place_worker(0, "forest").ok
    assert player.farm.cell(0, 2).kind == CellKind.FIELD
    assert player.farm.cell(0, 1).kind != CellKind.FIELD
    assert player.food == 2


def test_a090_plows_chosen_cell_at_round_start():
    from oyster_omelette.farmyard import CellKind as Kind

    game, player = _prep(food=3)
    player.occupations_played = ["A090"]
    player.farm.cells[0][0].kind = Kind.STONE_ROOM
    player.farm.cells[1][0].kind = Kind.STONE_ROOM
    game.return_home(force=True)
    game.effect_plow_cells = [(2, 4)]
    game.prepare_round()
    assert player.farm.cell(2, 4).kind == Kind.FIELD
