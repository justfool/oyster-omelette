"""A152 指定回家時免費打哪張職業。"""

from oyster_omelette.game import Game


def test_a152_can_play_specified_occupation_instead_of_first():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A152"]
    player.occupations_hand = ["A116", "A117"]
    player.food = 3
    game.effect_occupations = ["A117"]
    game.return_home(force=True)
    assert "A117" in player.occupations_played
    assert "A116" in player.occupations_hand
    assert player.food == 2
