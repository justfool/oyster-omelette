"""A097 指定烤麵包改打哪張免費職業。"""

from oyster_omelette.game import Game
from oyster_omelette.picks import FieldPicks


def test_a097_can_play_second_occupation_instead_of_first():
    game = Game.setup(1, round_cards=["sow_and_or_bake"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A097"]
    player.occupations_hand = ["A116", "A117"]
    player.grain = 1
    player.majors = ["fireplace_2"]
    player.has_fireplace = True
    game.effect_occupations = ["A117"]
    assert game.place_worker(0, "sow_and_or_bake", picks=FieldPicks(sow=False, bake=True)).ok
    assert "A117" in player.occupations_played
    assert "A116" in player.occupations_hand
    assert "A116" not in player.occupations_played
    assert player.grain == 1
