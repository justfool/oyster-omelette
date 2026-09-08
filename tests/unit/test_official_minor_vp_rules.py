"""正式次要讀 Card.vp；職業仍各 1 分。"""

from oyster_omelette.cards import occupation_points, play_minor
from oyster_omelette.game import Game
from oyster_omelette.scoring import score_player


def _ready(minors=None, occupations=None, **goods):
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player._game = game
    if occupations:
        player.occupations_played = list(occupations)
    if minors:
        player.minors_played = list(minors)
    for key, value in goods.items():
        setattr(player, key, value)
    return game, player


def test_b036_in_front_scores_four():
    _, player = _ready(minors=["B036"])
    assert score_player(player)["cards"] == 4
    assert occupation_points(player) == 4


def test_play_b036_scores_four():
    game, player = _ready(clay=2, food=2)
    player.minors_hand.append("B036")
    play_minor(player, "B036", game)
    assert "B036" in player.minors_played
    assert score_player(player)["cards"] == 4


def test_a016_zero_vp_is_zero():
    _, player = _ready(minors=["A016"])
    assert score_player(player)["cards"] == 0


def test_a063_scores_two():
    _, player = _ready(minors=["A063"])
    assert score_player(player)["cards"] == 2


def test_a039_scores_three():
    _, player = _ready(minors=["A039"])
    assert score_player(player)["cards"] == 3


def test_b033_face_minus_three_without_after_play():
    _, player = _ready(minors=["B033"])
    assert player.bonus_points == 0
    assert score_player(player)["cards"] == -3


def test_toy_wood_cart_still_one():
    _, player = _ready(minors=["wood_cart"])
    assert score_player(player)["cards"] == 1


def test_occupation_wood_collector_still_one():
    _, player = _ready(occupations=["wood_collector"])
    assert score_player(player)["cards"] == 1
    assert occupation_points(player) == 1


def test_a038_wood_house_bonus_without_face_one():
    _, player = _ready(minors=["A038"])
    assert score_player(player)["cards"] == 3


def test_b036_and_b033_sum_to_one():
    _, player = _ready(minors=["B036", "B033"])
    assert score_player(player)["cards"] == 1
    assert occupation_points(player) == 1
