"""A023 指定付石主發。"""

from oyster_omelette.game import Game


def test_a023_can_take_stone_oven_instead_of_clay_oven():
    game = Game.setup(1, round_cards=["western_quarry"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A023"]
    player.clay = 3
    player.stone = 1
    game.effect_major = "stone_oven"
    assert game.place_worker(0, "western_quarry").ok
    assert "stone_oven" in player.majors
    assert "clay_oven" not in player.majors
