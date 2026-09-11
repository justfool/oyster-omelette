"""A095 指定付石主發。"""

from oyster_omelette.game import Game


def test_a095_can_take_stone_oven_instead_of_fireplace():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A095"]
    player.clay = 3
    player.stone = 1
    game.space("fishing").accumulated = 2
    game.effect_major = "stone_oven"
    assert game.place_worker(0, "fishing").ok
    assert "stone_oven" in player.majors
    assert "fireplace_2" not in player.majors
    assert "fireplace_3" not in player.majors
