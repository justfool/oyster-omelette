"""Artifex 難度 3 卡效。"""

from oyster_omelette.cards import can_play_minor, play_minor, play_occupation
from oyster_omelette.farmyard import CellKind, place_field
from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_one_pasture, enclose_shape
from oyster_omelette.scoring import score_player, unused_spaces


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


def test_a006_gives_goods_for_workshops():
    game, player = _ready()
    player.majors = ["well", "joinery", "pottery", "basketmaker"]
    _play_min(game, player, "A006")
    assert player.stone == 1
    assert player.wood == 1
    assert player.clay == 1
    assert player.reed == 1
    assert "A006" not in player.minors_played


def test_a006_gives_nothing_without_those_majors():
    game, player = _ready()
    _play_min(game, player, "A006")
    assert player.stone == player.wood == player.clay == player.reed == 0


def test_a031_scores_majors_capped_by_unused():
    game, player = _ready(minors=["A031"])
    player.majors = ["well", "joinery"]
    unused = unused_spaces(player)
    assert unused >= 2
    assert score_player(player)["cards"] >= 1 + 2


def test_a057_needs_four_unused_then_pays_for_sheep_and_cattle():
    game, player = _ready(wood=2, sheep=3, cattle=2)
    player.minors_hand = ["A057"]
    assert can_play_minor(player, "A057", game)
    play_minor(player, "A057", game)
    # 3 羊 → 3 食；2 牛 → 3 食
    assert player.food == 2 + 3 + 3
    assert player.wood == 0


def test_a057_rejected_when_few_unused():
    game, player = _ready(wood=2)
    for row in player.farm.cells:
        for cell in row:
            if cell.kind == CellKind.EMPTY:
                cell.kind = CellKind.FIELD
    player.minors_hand = ["A057"]
    assert not can_play_minor(player, "A057", game)


def test_a064_pays_wood_and_stone_and_food_per_harvested_grain_field():
    game, player = _ready(wood=1, stone=2)
    player.minors_hand.append("A064")
    play_minor(player, "A064", game, pay="stone")
    assert player.wood == 0
    assert player.stone == 0
    place_field(player.farm, 0, 2)
    player.farm.cell(0, 2).crop = "grain"
    player.farm.cell(0, 2).crop_count = 3
    from oyster_omelette.effects import after_harvest_fields

    after_harvest_fields(game, player)
    assert player.food == 2 + 1


def test_a065_needs_three_fields_and_gives_grain_before_sow():
    game = Game.setup(1, round_cards=["sow_and_or_bake"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player._game = game
    player.minors_hand = ["A065"]
    assert not can_play_minor(player, "A065", game)
    place_field(player.farm, 0, 2)
    place_field(player.farm, 0, 3)
    place_field(player.farm, 1, 2)
    play_minor(player, "A065", game)
    player.grain = 0
    assert game.place_worker(0, "sow_and_or_bake").ok
    assert player.farm.cell(0, 2).crop == "grain"
    assert player.grain == 0


def test_a066_grain_when_already_has_that_animal():
    game = Game.setup(1, round_cards=["sheep"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A066"]
    player.sheep = 1
    game.space("sheep").accumulated = 1
    assert game.place_worker(0, "sheep").ok
    assert player.grain == 1


def test_a066_no_grain_when_first_animal_of_type():
    game = Game.setup(1, round_cards=["sheep"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A066"]
    player.sheep = 0
    game.space("sheep").accumulated = 1
    assert game.place_worker(0, "sheep").ok
    assert player.grain == 0


def test_a079_gives_clay_stone_when_sowing_vegetable():
    game = Game.setup(1, round_cards=["sow_and_or_bake"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A079"]
    player.vegetable = 1
    place_field(player.farm, 0, 2)
    from oyster_omelette.picks import FieldPicks

    assert game.place_worker(
        0,
        "sow_and_or_bake",
        picks=FieldPicks(sow=True, bake=False, sow_plants=[(0, 2, "vegetable")]),
    ).ok
    assert player.clay == 1
    assert player.stone == 1


def test_a099_scores_two_per_large_pasture():
    game, player = _ready(played=["A099"])
    enclose_shape(player.farm, {(0, 2), (0, 3), (1, 2)})
    enclose_one_pasture(player.farm)
    assert score_player(player)["cards"] == 1 + 2


def test_a101_scores_cooking_improvements():
    game, player = _ready(played=["A101"])
    player.majors = ["fireplace_2", "clay_oven", "well"]
    assert score_player(player)["cards"] == 1 + 2


def test_a103_food_take_gives_veg_grain_or_reed():
    game, player = _ready(played=["A103"])
    game.space("fishing").accumulated = 1
    assert game.place_worker(0, "fishing").ok
    assert player.vegetable == 1
    game.return_home(force=True)
    game.prepare_round()
    game.space("fishing").accumulated = 2
    assert game.place_worker(0, "fishing").ok
    assert player.grain == 1
    game.return_home(force=True)
    game.prepare_round()
    game.space("fishing").accumulated = 3
    assert game.place_worker(0, "fishing").ok
    assert player.reed == 1


def test_a105_plow_gives_clay_and_food():
    game, player = _ready(played=["A105"])
    food_before = player.food
    assert game.place_worker(0, "farmland").ok
    assert player.clay == 1
    assert player.food == food_before + 1
    assert player.farm.field_count() == 1


def test_a106_last_crop_gives_food():
    game, player = _ready(played=["A106"])
    place_field(player.farm, 0, 2)
    place_field(player.farm, 0, 3)
    player.farm.cell(0, 2).crop = "grain"
    player.farm.cell(0, 2).crop_count = 1
    player.farm.cell(0, 3).crop = "vegetable"
    player.farm.cell(0, 3).crop_count = 1
    from oyster_omelette.effects import after_harvest_fields

    after_harvest_fields(game, player)
    assert player.food == 2 + 2 + 1


def test_a109_food_when_playing_minor_on_major_or_minor():
    game = Game.setup(1, round_cards=["major_or_minor"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player._game = game
    player.occupations_played = ["A109"]
    player.minors_hand = ["A007"]
    player.wood = 1
    from oyster_omelette.picks import CardPicks

    food_before = player.food
    assert game.place_worker(0, "major_or_minor", picks=CardPicks(major="", minor="A007")).ok
    assert player.food == food_before + 3


def test_a121_clay_on_play_and_clay_pit_and_lessons():
    game, player = _ready()
    _play_occ(game, player, "A121")
    assert player.clay == 1
    assert game.place_worker(0, "clay_pit").ok
    assert player.clay == 1 + 1 + 1


def test_a122_goods_on_grain_utilization():
    game = Game.setup(1, round_cards=["sow_and_or_bake"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A122"]
    place_field(player.farm, 0, 2)
    player.grain = 1
    from oyster_omelette.picks import FieldPicks

    assert game.place_worker(0, "sow_and_or_bake", picks=FieldPicks(sow=True, bake=False)).ok
    assert player.clay == 2
    assert player.wood == 1


def test_a124_stone_before_round_spaces_5_to_7():
    cards = [
        "fences",
        "major_or_minor",
        "sheep",
        "sow_and_or_bake",
        "western_quarry",
        "vegetable_seeds",
        "wild_boar",
    ] + ["cattle"] * 7
    game = Game.setup(1, round_cards=cards)
    player = game.players[0]
    player.occupations_played = ["A124"]
    for _ in range(5):
        if game.work_phase:
            game.return_home(force=True)
        game.prepare_round()
    assert game.place_worker(0, "western_quarry").ok
    assert player.stone == 2


def test_a134_play_goods_and_score_full_pastures():
    game, player = _ready()
    _play_occ(game, player, "A134")
    assert player.wood == 1
    assert player.clay == 1
    enclose_one_pasture(player.farm)
    player.sheep = 2
    from oyster_omelette.animals import sync_animals

    sync_animals(player)
    assert score_player(player)["cards"] == 1 + 1


def test_a145_reed_at_end_of_harvest():
    game, player = _ready(played=["A145"])
    from oyster_omelette.harvest import harvest

    harvest(game)
    assert player.reed == 1


def test_a153_bonus_once_at_five_boars():
    game, player = _ready(played=["A153"])
    player.wild_boar = 5
    from oyster_omelette.effects import after_animals

    after_animals(player)
    assert player.bonus_points == 3
    after_animals(player)
    assert player.bonus_points == 3


def test_a157_food_if_lessons_empty_when_returning():
    game, player = _ready(played=["A157"])
    food_before = player.food
    game.return_home(force=True)
    assert player.food == food_before + 1


def test_a157_no_food_if_lessons_occupied():
    game, player = _ready(played=["A157"])
    game.place_worker(0, "lessons")
    food = player.food
    game.return_home(force=True)
    assert player.food == food
