"""A003 指定 3 張職業再隨機打出。"""

from oyster_omelette.cards import play_minor
from oyster_omelette.game import Game


def test_a003_specified_pool_leaves_the_fourth_in_hand(monkeypatch):
    game = Game.setup(1)
    player = game.players[0]
    player.minors_hand = ["A003"]
    player.occupations_hand = ["A116", "A121", "A117", "A099"]
    player.wood = 1
    game.effect_occupations = ["A121", "A117", "A099"]
    monkeypatch.setattr("random.choice", lambda seq: "A099" if "A099" in seq else seq[0])
    play_minor(player, "A003", game)
    assert "A099" in player.occupations_played
    assert "A116" in player.occupations_hand
    assert "A116" not in player.occupations_played
