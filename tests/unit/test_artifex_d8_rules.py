"""Artifex 難度 8 卡效。"""

from oyster_omelette.game import Game
from oyster_omelette.picks import ExpandPicks


def _ready(played=None, round_cards=None, players=1, **goods):
    kwargs = {}
    if round_cards is not None:
        kwargs["round_cards"] = round_cards
    game = Game.setup(players, **kwargs)
    game.prepare_round()
    player = game.players[0]
    player._game = game
    if played:
        player.occupations_played = list(played)
    for key, value in goods.items():
        setattr(player, key, value)
    return game, player


def test_a129_expansion_also_takes_grain_seeds():
    game, player = _ready(played=["A129"], wood=5, reed=2)
    assert game.place_worker(
        0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=False, continue_expand=False)
    ).ok
    assert player.grain == 1
    assert player.farm.room_count() >= 3


def test_a129_grain_seeds_also_builds_room():
    game, player = _ready(played=["A129"], wood=5, reed=2)
    assert game.place_worker(0, "grain_seeds").ok
    assert player.grain == 1
    assert player.farm.room_count() >= 3


def test_a129_uses_the_other_space_even_if_occupied():
    game = Game.setup(2)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A129"]
    player.wood = 5
    player.reed = 2
    player.unplaced_workers = 1
    game.players[1].unplaced_workers = 0
    assert game.place_worker(0, "day_laborer").ok
    game.players[1].unplaced_workers = 1
    game._turn_from = 1
    game.current_player_index = 1
    assert game.place_worker(1, "grain_seeds").ok
    player.unplaced_workers = 1
    game._turn_from = 0
    game.current_player_index = 0
    assert game.place_worker(
        0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=False, continue_expand=False)
    ).ok
    assert player.grain == 1


def test_a130_reuses_second_space_with_later_person():
    game, player = _ready(played=["A130"])
    player.family_members = 3
    player.unplaced_workers = 3
    food = player.food
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(0, "day_laborer").ok
    assert player.food == food + 2
    assert game.place_worker(0, "day_laborer").ok
    assert player.food == food + 4


def test_a130_only_once_per_round():
    game, player = _ready(played=["A130"])
    player.family_members = 4
    player.unplaced_workers = 4
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(0, "day_laborer").ok
    assert game.place_worker(0, "day_laborer").ok
    assert game.place_worker(0, "day_laborer").ok is False
