"""A027 指定付 1 磚 1 石蓋哪種爐。"""

from oyster_omelette.cards import play_minor
from oyster_omelette.game import Game


def test_a027_can_take_stone_oven_instead_of_clay_oven():
    game = Game.setup(1)
    player = game.players[0]
    player.majors = ["fireplace_2", "hearth_4"]
    player.has_fireplace = True
    player.clay = 1
    player.stone = 1
    player.minors_hand = ["A027"]
    game.effect_major = "stone_oven"
    play_minor(player, "A027", game)
    assert "stone_oven" in player.majors
    assert "clay_oven" not in player.majors
    assert player.wood == 2
    assert player.clay == 0
    assert player.stone == 0
