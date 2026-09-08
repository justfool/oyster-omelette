"""A023 採石蓋爐後立刻烤。"""

from oyster_omelette.game import Game


def _ready(**goods):
    game = Game.setup(1, round_cards=["western_quarry"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A023"]
    for key, value in goods.items():
        setattr(player, key, value)
    return game, player


def test_a023_quarry_clay_oven_bakes_one_grain_for_five():
    game, player = _ready(clay=3, grain=1, food=0)
    assert game.place_worker(0, "western_quarry").ok
    assert "clay_oven" in player.majors
    assert player.grain == 0
    assert player.food == 5


def test_a023_quarry_clay_oven_without_grain_keeps_food():
    game, player = _ready(clay=3, grain=0, food=2)
    assert game.place_worker(0, "western_quarry").ok
    assert "clay_oven" in player.majors
    assert player.grain == 0
    assert player.food == 2
