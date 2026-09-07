"""A150 圍籬走付費的一般圍籬。"""

from oyster_omelette.farmyard import build_one_stable
from oyster_omelette.game import Game
from oyster_omelette.pastures import pasture_count


def _ready():
    game = Game.setup(4, round_cards=["fences"] * 14)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A150"]
    assert game.space("traveling_players") is not None
    return game, player


def _other_uses_traveling_players(game):
    assert game.place_worker(0, "day_laborer").ok
    assert game.place_worker(1, "traveling_players").ok


def test_a150_zero_wood_does_not_fence_for_free():
    game, player = _ready()
    player.wood = 0
    player.reed = 0
    _other_uses_traveling_players(game)
    assert pasture_count(player.farm) == 0
    assert player.wood == 0


def test_a150_four_wood_pays_for_one_pasture_when_cannot_build():
    game, player = _ready()
    for _ in range(4):
        assert build_one_stable(player.farm)
    player.wood = 4
    player.reed = 0
    _other_uses_traveling_players(game)
    assert pasture_count(player.farm) == 1
    assert player.wood == 0


def test_a150_still_builds_room_when_other_uses_traveling_players():
    game, player = _ready()
    player.wood = 5
    player.reed = 2
    _other_uses_traveling_players(game)
    assert player.farm.room_count() >= 3
