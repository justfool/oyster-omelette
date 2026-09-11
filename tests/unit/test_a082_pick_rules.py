"""A082 指定從堆到 4 的建材格拿 1 個。"""

from oyster_omelette.game import Game


def test_a082_can_take_clay_instead_of_wood():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A082"]
    game.space("forest").accumulated = 4
    game.space("clay_pit").accumulated = 4
    game.effect_space = "clay_pit"
    clay = player.clay
    assert game.place_worker(0, "day_laborer").ok
    assert player.clay == clay + 1
    assert player.wood == 0
    assert game.space("clay_pit").accumulated == 3
    assert game.space("forest").accumulated == 4
