"""Artifex 難度 2 卡效。"""

from oyster_omelette.cards import can_play_minor, play_minor, play_occupation
from oyster_omelette.farmyard import CellKind, place_field
from oyster_omelette.game import Game


def _ready(played=None, minors=None, **goods):
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player._game = game
    if played:
        player.occupations_played = list(played)
    if minors:
        player.minors_played = list(minors)
    for key, value in goods.items():
        setattr(player, key, value)
    return game, player


def _play_min(game, player, card_id):
    player.minors_hand.append(card_id)
    play_minor(player, card_id, game)


def _play_occ(game, player, card_id):
    player.occupations_hand.append(card_id)
    play_occupation(player, card_id, game)


def _plant(player, row, col, crop):
    place_field(player.farm, row, col)
    cell = player.farm.cell(row, col)
    assert cell.kind == CellKind.FIELD
    cell.crop = crop
    cell.crop_count = 1 if crop == "vegetable" else 2


def test_a007_pays_wood_for_food_and_grain():
    game, player = _ready(wood=1, food=2)
    _plant(player, 0, 2, "grain")
    _plant(player, 0, 3, "grain")
    _plant(player, 1, 2, "vegetable")
    _play_min(game, player, "A007")
    assert player.wood == 0
    assert player.food == 4
    assert player.grain == 1
    assert "A007" not in player.minors_played


def test_a007_empty_fields_give_nothing():
    game, player = _ready(wood=1, food=2)
    place_field(player.farm, 0, 2)
    _play_min(game, player, "A007")
    assert player.wood == 0
    assert player.food == 2
    assert player.grain == 0


def test_a008_needs_two_occupations_and_two_improvements():
    game, player = _ready(reed=1)
    player.minors_hand = ["A008"]
    assert not can_play_minor(player, "A008", game)
    player.occupations_played = ["A116", "A090"]
    assert not can_play_minor(player, "A008", game)
    player.majors = ["fireplace_2", "clay_oven"]
    assert can_play_minor(player, "A008", game)
    play_minor(player, "A008", game)
    assert player.grain == 1
    assert player.vegetable == 1
    assert player.reed == 0


def test_a117_gives_wood_per_improvement():
    game, player = _ready(minors=["A042"])
    player.majors = ["fireplace_2"]
    _play_occ(game, player, "A117")
    assert player.wood == 2


def test_a117_with_no_improvements_gives_nothing():
    game, player = _ready()
    _play_occ(game, player, "A117")
    assert player.wood == 0


def test_a042_grove_is_not_the_forest_space():
    game = Game.setup(3)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A042"]
    food_before = player.food
    assert game.place_worker(0, "grove_3p").ok
    assert player.wood == 2
    assert player.food == food_before


def test_a051_traveling_players_is_not_fishing():
    game = Game.setup(4)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A051"]
    food_before = player.food
    assert game.place_worker(0, "traveling_players").ok
    assert player.food == food_before + 1
