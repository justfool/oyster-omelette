"""Artifex 難度 4 卡效。"""

from oyster_omelette.cards import can_play_minor, play_minor, play_occupation
from oyster_omelette.farmyard import place_field
from oyster_omelette.game import Game
from oyster_omelette.majors import bake_best, can_cook, cook_table
from oyster_omelette.pastures import enclose_one_pasture, pasture_count
from oyster_omelette.picks import ExpandPicks


def _ready(played=None, minors=None, round_cards=None, **goods):
    kwargs = {}
    if round_cards is not None:
        kwargs["round_cards"] = round_cards
    game = Game.setup(1, **kwargs)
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


def test_a001_free_stable_on_one_cell_pasture():
    game, player = _ready()
    enclose_one_pasture(player.farm)
    _play_min(game, player, "A001")
    cell = next(
        player.farm.cell(r, c) for r in range(3) for c in range(5) if player.farm.cell(r, c).stable
    )
    assert cell.stable


def test_a020_plows_two_fields_for_one_grain():
    game, player = _ready(grain=1)
    _play_min(game, player, "A020")
    assert player.farm.field_count() == 2
    assert player.grain == 0


def test_a020_needs_food_after_round_3():
    game, player = _ready(grain=1, food=0)
    game.round = 4
    player.minors_hand = ["A020"]
    assert not can_play_minor(player, "A020", game)
    player.food = 1
    assert can_play_minor(player, "A020", game)


def test_a030_bake_exchanges_grain_for_food_and_point():
    game, player = _ready(minors=["A030"], grain=1)
    player.majors = ["fireplace_2"]
    player.has_fireplace = True
    bake_best(player, 0)
    assert player.grain == 0
    assert player.food == 2 + 2
    assert player.bonus_points == 1


def test_a037_wood_on_renovate_for_point_and_grain():
    game, player = _ready(minors=["A037"], wood=2, clay=2, reed=1)
    from oyster_omelette.actions import _do_renovate

    _do_renovate(player, game)
    assert player.wood == 1
    assert player.grain == 1
    assert player.bonus_points == 1


def test_a041_hearth_upgrade_gives_wood_and_veg():
    game, player = _ready(minors=["A041"])
    player.majors = ["fireplace_2"]
    player.has_fireplace = True
    game.major_supply = ["hearth_4"]
    from oyster_omelette.majors import take_major

    take_major(player, game.major_supply, "hearth_4", game)
    assert player.wood == 2
    assert player.vegetable == 1


def test_a043_schedules_food_after_stables():
    game, player = _ready(minors=["A043"], wood=2, sheep=1)
    assert game.place_worker(0, "farm_expansion", picks=ExpandPicks(rooms=False, stables=True)).ok
    assert any(bag.get("food") for bag in player.round_goods.values())


def test_a045_schedules_food_after_leaving_wood_house():
    game, player = _ready(minors=["A045"], clay=2, reed=1)
    from oyster_omelette.actions import _do_renovate

    _do_renovate(player, game)
    assert sum(bag.get("food", 0) for bag in player.round_goods.values()) == 6


def test_a046_sheep_schedules_food():
    game, player = _ready(minors=["A046"], round_cards=["sheep"] + ["fences"] * 13)
    enclose_one_pasture(player.farm)
    assert pasture_count(player.farm) == 1
    game.space("sheep").accumulated = 1
    assert game.place_worker(0, "sheep").ok
    assert sum(bag.get("food", 0) for bag in player.round_goods.values()) == 2


def test_a047_food_per_fence_on_play():
    game, player = _ready(wood=1)
    enclose_one_pasture(player.farm)
    _play_min(game, player, "A047")
    assert sum(bag.get("food", 0) for bag in player.round_goods.values()) >= 1


def test_a049_food_when_reed_piles_on_nonempty():
    game, player = _ready(minors=["A049"])
    game.space("reed_bank").accumulated = 1
    game.return_home(force=True)
    game.prepare_round()
    assert player.food == 2 + 1


def test_a052_food_on_forest_if_pigs_on_market():
    game, player = _ready(minors=["A052"], round_cards=["wild_boar"] + ["fences"] * 13)
    game.round = 7
    game.space("wild_boar").accumulated = 1
    assert game.place_worker(0, "forest").ok
    assert player.food == 2 + 2


def test_a060_returns_fireplace_and_cooks_better():
    game, player = _ready()
    player.majors = ["fireplace_2"]
    player.has_fireplace = True
    player.minors_hand = ["A060"]
    play_minor(player, "A060", game)
    assert "fireplace_2" not in player.majors
    assert can_cook(player)
    assert cook_table(player)["cattle"] == 5


def test_a068_veg_when_fences_meet_round():
    game, player = _ready(minors=["A068"], wood=8, round_cards=["fences"] + ["sheep"] * 13)
    place_field(player.farm, 0, 2)
    assert game.place_worker(0, "fences").ok
    assert player.vegetable >= 1


def test_a074_schedules_wood_after_stables():
    game, player = _ready(minors=["A074"], wood=3)
    assert game.place_worker(0, "farm_expansion", picks=ExpandPicks(rooms=False, stables=True)).ok
    assert any(bag.get("wood") for bag in player.round_goods.values())


def test_a076_exchanges_grain_for_clay_at_round_start():
    game, player = _ready(minors=["A076"], clay=1, grain=1)
    game.return_home(force=True)
    game.prepare_round()
    assert player.clay == 3
    assert player.grain == 0
    assert player.food == 2 + 1


def test_a089_schedules_free_stables():
    game, player = _ready()
    enclose_one_pasture(player.farm)
    _play_occ(game, player, "A089")
    assert 4 in player.round_goods
    game.return_home(force=True)
    game.round = 3
    game.prepare_round()
    assert any(player.farm.cell(r, c).stable for r in range(3) for c in range(5))


def test_a091_pays_food_to_plow_after_forest():
    game, player = _ready(played=["A091"], food=5)
    assert game.place_worker(0, "forest").ok
    assert player.farm.field_count() == 1
    assert player.food == 5 - 3


def test_a104_wood_or_food_from_wood_piles_at_harvest():
    game, player = _ready(played=["A104"])
    game.space("forest").accumulated = 3
    from oyster_omelette.effects import after_harvest_fields

    after_harvest_fields(game, player)
    assert player.food == 2 + 1


def test_a107_food_when_first_person_takes_five():
    game, player = _ready(played=["A107"])
    game.space("forest").accumulated = 5
    assert game.place_worker(0, "forest").ok
    assert player.food == 2 + 1


def test_a115_sows_one_field_after_forest():
    game, player = _ready(played=["A115"], grain=1)
    place_field(player.farm, 0, 2)
    assert game.place_worker(0, "forest").ok
    assert player.farm.cell(0, 2).crop == "grain"


def test_a118_wood_and_can_buy_more_at_harvest():
    game, player = _ready(played=["A118"], food=4)
    from oyster_omelette.effects import after_harvest_fields

    after_harvest_fields(game, player)
    assert player.wood == 1 + 2
    assert player.food == 4 - 2


def test_a126_goods_before_early_round_spaces():
    cards = ["sheep", "major_or_minor", "fences", "sow_and_or_bake"] + ["cattle"] * 10
    game, player = _ready(played=["A126"], round_cards=cards)
    game.space("sheep").accumulated = 1
    assert game.place_worker(0, "sheep").ok
    assert player.wood >= 1


def test_a139_fireplace_on_play_and_food_on_hollow():
    game = Game.setup(3)
    game.prepare_round()
    player = game.players[0]
    player._game = game
    player.clay = 2
    _play_occ(game, player, "A139")
    assert any(m.startswith("fireplace") for m in player.majors)
    assert game.place_worker(0, "hollow_3p").ok
    assert player.food == 2 + 1


def test_a141_veg_when_day_laborer_and_grain_occupied():
    game = Game.setup(2)
    game.prepare_round()
    game.players[0].occupations_played = ["A141"]
    assert game.place_worker(0, "day_laborer").ok
    assert game.place_worker(1, "grain_seeds").ok
    food_veg = game.players[0].vegetable
    game.return_home(force=True)
    assert game.players[0].vegetable == food_veg + 1


def test_a146_bonus_good_for_exact_food_take():
    game, player = _ready(played=["A146"])
    game.space("fishing").accumulated = 2
    assert game.place_worker(0, "fishing").ok
    assert player.stone == 1


def test_a163_resource_market_bonus_by_person_number():
    game = Game.setup(3)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A163"]
    assert game.place_worker(0, "resource_market_3p").ok
    assert player.wood == 1


def test_a168_free_sheep_after_lessons():
    game, player = _ready(played=["A168"])
    player.occupations_hand = ["A121"]
    assert game.place_worker(0, "lessons").ok
    assert player.sheep == 1
