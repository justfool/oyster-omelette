"""A149 指定賣藝後蓋房格。"""

from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game


def test_a149_specified_cell_builds_only_that_room():
    game = Game.setup(4, round_cards=["fences"] * 14)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A149"]
    player.wood = 10
    player.reed = 2
    game.board.add_space("traveling_players")
    game.space("traveling_players").accumulated = 1
    game.effect_build_cell = (2, 0)
    assert game.place_worker(0, "traveling_players").ok
    assert player.farm.cell(2, 0).kind == CellKind.WOOD_ROOM
    assert player.farm.cell(0, 1).kind == CellKind.EMPTY
    assert player.farm.room_count() == 3
    assert player.wood == 5
    assert player.reed == 1
