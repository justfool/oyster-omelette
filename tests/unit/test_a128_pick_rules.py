"""A128 指定折扣蓋房格。"""

from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game


def test_a128_can_build_specified_room_instead_of_first_legal():
    game = Game.setup(3)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A128"]
    player.farm.cell(0, 0).kind = CellKind.CLAY_ROOM
    player.farm.cell(1, 0).kind = CellKind.CLAY_ROOM
    player.clay = 4
    player.reed = 2
    game.effect_build_cell = (2, 0)
    player.unplaced_workers = 1
    game.players[1].unplaced_workers = 0
    game.players[2].unplaced_workers = 0
    assert game.place_worker(0, "forest").ok
    game.players[1].unplaced_workers = 1
    game._turn_from = 1
    game.current_player_index = 1
    assert game.place_worker(1, "reed_bank").ok
    assert player.farm.cell(2, 0).kind == CellKind.CLAY_ROOM
    assert player.farm.cell(0, 1).kind == CellKind.EMPTY
    assert player.farm.room_count() == 3
    assert player.clay == 0
