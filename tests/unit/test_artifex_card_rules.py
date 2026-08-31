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


def test_a004_pay_choices_only_when_both_affordable():
    from oyster_omelette.cards import minor_pay_choices

    game, player = _ready(food=2, grain=1)
    labels = [label for label, _pay in minor_pay_choices(player, "A004")]
    assert any("食" in label for label in labels)
    assert any("小麥" in label for label in labels)
    player.grain = 0
    assert minor_pay_choices(player, "A004") == []


def test_a004_cannot_play_without_food_or_grain():
    game, player = _ready(food=0, grain=0)
    player.minors_hand = ["A004"]
    assert not can_play_minor(player, "A004", game)


def test_a004_pays_food_by_default_when_both_affordable():
    game, player = _ready(food=2, grain=1)
    _play_min(game, player, "A004")
    assert player.food == 0
    assert player.grain == 1
    assert player.wood == 2
    assert "A004" not in player.minors_played


def test_a004_can_pay_grain_instead():
    game, player = _ready(food=2, grain=1)
    player.minors_hand.append("A004")
    play_minor(player, "A004", game, pay="grain")
    assert player.food == 2
    assert player.grain == 0
    assert player.wood == 2


def test_a004_extra_wood_when_more_rooms_than_people():
    from oyster_omelette.farmyard import first_legal_room, place_room

    game, player = _ready(food=2)
    place_room(player.farm, *first_legal_room(player.farm))
    assert player.farm.room_count() == 3
    assert player.family_size() == 2
    _play_min(game, player, "A004")
    assert player.wood == 4


def test_a004_meeting_place_can_choose_grain():
    from oyster_omelette.picks import CardPicks

    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.minors_hand = ["A004"]
    player.food = 2
    player.grain = 1
    assert game.place_worker(
        0, "meeting_place", picks=CardPicks(minor="A004", minor_pay="grain")
    ).ok
    assert player.food == 2
    assert player.grain == 0
    assert player.wood == 2


def test_a004_rejects_grain_pay_when_no_grain():
    from oyster_omelette.picks import CardPicks

    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.minors_hand = ["A004"]
    player.food = 2
    player.grain = 0
    result = game.place_worker(0, "meeting_place", picks=CardPicks(minor="A004", minor_pay="grain"))
    assert not result.ok
    assert result.error == "cannot_play_minor"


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
