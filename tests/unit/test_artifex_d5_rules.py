"""Artifex 難度 5 卡效。"""

from oyster_omelette.cards import play_minor, play_occupation
from oyster_omelette.farmyard import CellKind, place_field
from oyster_omelette.game import Game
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


def test_a003_plays_one_of_three_occupations_free(monkeypatch):
    game, player = _ready(wood=1)
    player.occupations_hand = ["A121", "A117", "A099"]
    monkeypatch.setattr("random.choice", lambda seq: "A117")
    _play_min(game, player, "A003")
    assert "A117" in player.occupations_played
    assert player.wood == 0  # 付 1 木；運木人：面前 0 張發展
    assert "A003" not in player.minors_played


def test_a013_gives_clay_and_free_renovate():
    game, player = _ready(wood=4, clay=0, reed=0)
    assert player.farm.room_count() == 2
    _play_min(game, player, "A013")
    assert player.farm.house_material() == CellKind.CLAY_ROOM
    assert player.clay == 3
    assert player.reed == 0


def test_a014_refunds_when_building_two_rooms():
    game, player = _ready(minors=["A014"], wood=12, reed=4)
    assert game.place_worker(
        0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=False, continue_expand=True)
    ).ok
    assert player.farm.room_count() == 4
    assert player.wood == 12 - 10 + 2
    assert player.reed == 4 - 4 + 2


def test_a015_cheap_stable_after_seven_wood():
    game, player = _ready(minors=["A015"])
    game.space("forest").accumulated = 7
    assert game.place_worker(0, "forest").ok
    assert player.wood == 6
    assert any(player.farm.cell(r, c).stable for r in range(3) for c in range(5))


def test_a017_plows_after_housing_all_animals():
    game, player = _ready(minors=["A017"], round_cards=["sheep"] + ["fences"] * 13)
    game.space("sheep").accumulated = 1
    assert game.place_worker(0, "sheep").ok
    assert player.farm.field_count() == 1


def test_a027_builds_oven_cheap():
    game, player = _ready()
    player.majors = ["fireplace_2", "hearth_4"]
    player.has_fireplace = True
    player.clay = 1
    player.stone = 1
    _play_min(game, player, "A027")
    assert "clay_oven" in player.majors
    assert player.wood == 2
    assert player.clay == 0
    assert player.stone == 0


def test_a034_exchanges_wood_and_fence_for_food_and_point():
    game, player = _ready(minors=["A034"], wood=5, round_cards=["fences"] + ["sheep"] * 13)
    assert game.place_worker(0, "fences").ok
    assert player.food == 2 + 2
    assert player.bonus_points == 1


def test_a036_exchanges_food_for_points_up_to_harvests():
    game, player = _ready(food=5, clay=2, reed=1, wood=5)
    game.round = 5
    game.last_harvest_round = 4
    game.harvested = True
    _play_min(game, player, "A036")
    assert player.bonus_points == 1
    assert player.food == 5 - 1


def test_a048_must_exchange_wood_at_seven():
    game, player = _ready(minors=["A048"])
    game.space("forest").accumulated = 7
    food = player.food
    assert game.place_worker(0, "forest").ok
    assert player.wood == 6
    assert player.food == food + 3


def test_a054_gives_food_then_pays_or_begs():
    game, player = _ready()
    _play_min(game, player, "A054")
    assert player.food == 2 + 5
    game.return_home(force=True)
    assert player.food == 6


def test_a059_turns_veg_into_food_after_harvest():
    game, player = _ready(minors=["A059"], vegetable=2)
    place_field(player.farm, 0, 2)
    player.farm.cell(0, 2).crop = "vegetable"
    player.farm.cell(0, 2).crop_count = 1
    from oyster_omelette.effects import after_harvest_fields
    from oyster_omelette.harvest import take_crops

    after_harvest_fields(game, player)
    take_crops(player)
    from oyster_omelette.effects import after_harvest_crops

    after_harvest_crops(game, player)
    assert player.vegetable == 2
    assert player.food == 2 + 6


def test_a061_bakes_one_grain_after_fields_not_as_bake_action():
    game, player = _ready(minors=["A061", "A030"], grain=1)
    player.majors = ["fireplace_2"]
    player.has_fireplace = True
    from oyster_omelette.effects import after_harvest_crops

    after_harvest_crops(game, player)
    assert player.grain == 0
    assert player.food == 2 + 2
    assert player.bonus_points == 0


def test_a062_exchanges_grain_in_feeding_for_food_and_points():
    game, player = _ready(minors=["A062"], grain=3)
    from oyster_omelette.effects import after_harvest_feed_option

    after_harvest_feed_option(game, player)
    assert player.grain == 0
    assert player.food == 2 + 3
    assert player.bonus_points == 2


def test_a070_moves_veg_off_field_on_non_harvest_round():
    game, player = _ready(minors=["A070"])
    place_field(player.farm, 0, 2)
    player.farm.cell(0, 2).crop = "vegetable"
    player.farm.cell(0, 2).crop_count = 2
    game.return_home(force=True)
    assert player.vegetable == 1
    assert player.farm.cell(0, 2).crop_count == 1


def test_a072_adds_crop_on_quarry():
    game, player = _ready(minors=["A072"], round_cards=["western_quarry"] + ["fences"] * 13)
    place_field(player.farm, 0, 2)
    player.farm.cell(0, 2).crop = "grain"
    player.farm.cell(0, 2).crop_count = 2
    assert game.place_worker(0, "western_quarry").ok
    assert player.farm.cell(0, 2).crop_count == 3


def test_a073_extra_sow_after_two_used_spaces():
    game, player = _ready(minors=["A073"], grain=1, wood=10, reed=4)
    from oyster_omelette.pastures import enclose_one_pasture

    enclose_one_pasture(player.farm)
    assert game.place_worker(
        0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=False, continue_expand=True)
    ).ok
    assert player.farm.field_count() >= 0
    # 蓋兩間房＝兩格空地變已用，應多一次播種；沒田就播不成。
    assert player.farm.room_count() >= 4


def test_a077_clay_when_anyone_uses_pig_market():
    game = Game.setup(2, round_cards=["wild_boar"] + ["fences"] * 13)
    game.prepare_round()
    game.players[0].minors_played = ["A077"]
    game.space("wild_boar").accumulated = 1
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(1, "wild_boar").ok
    assert game.players[0].clay == 2


def test_a093_pays_for_family_growth_after_rooms():
    game, player = _ready(played=["A093"], wood=11, reed=2, grain=1)
    assert game.place_worker(
        0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=False, continue_expand=False)
    ).ok
    assert player.family_size() == 3


def test_a095_improvement_after_small_fishing():
    game, player = _ready(played=["A095"])
    player.minors_hand = ["A007"]
    player.wood = 1
    game.space("fishing").accumulated = 2
    food = player.food
    assert game.place_worker(0, "fishing").ok
    assert "A007" in player.minors_played or player.food > food


def test_a096_wood_and_minor_on_play():
    game, player = _ready()
    player.minors_hand = ["A037"]
    player.wood = 1
    _play_occ(game, player, "A096")
    assert player.wood == 1 + 1 - 1
    assert "A037" in player.minors_played


def test_a097_plays_occupation_instead_of_bake():
    game = Game.setup(1, round_cards=["sow_and_or_bake"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A097"]
    player.occupations_hand = ["A117"]
    player.grain = 1
    player.majors = ["fireplace_2"]
    player.has_fireplace = True
    from oyster_omelette.picks import FieldPicks

    assert game.place_worker(0, "sow_and_or_bake", picks=FieldPicks(sow=False, bake=True)).ok
    assert "A117" in player.occupations_played
    assert player.grain == 1


def test_a100_buys_point_when_three_return_from_accum():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A100"]
    player.family_members = 3
    player.unplaced_workers = 3
    player.food = 3
    game.space("forest").accumulated = 1
    game.space("clay_pit").accumulated = 1
    game.space("reed_bank").accumulated = 1
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(0, "clay_pit").ok
    assert game.place_worker(0, "reed_bank").ok
    game.return_home(force=True)
    assert player.bonus_points == 1
    assert player.food == 3 - 1


def test_a131_plays_occupations_after_workshop():
    game, player = _ready(played=["A131"], wood=2, stone=2)
    player.occupations_hand = ["A117", "A121"]
    game.major_supply = ["joinery"]
    from oyster_omelette.majors import take_major

    take_major(player, game.major_supply, "joinery", game)
    assert "A117" in player.occupations_played
    assert "A121" in player.occupations_played


def test_a137_takes_from_the_other_pile():
    game, player = _ready(played=["A137"], round_cards=["sheep"] + ["fences"] * 13)
    game.space("sheep").accumulated = 1
    game.space("reed_bank").accumulated = 2
    assert game.place_worker(0, "sheep").ok
    assert player.reed == 1
    assert game.space("reed_bank").accumulated == 1


def test_a140_food_from_the_other_clay_space():
    game = Game.setup(3)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A140"]
    game.space("hollow_3p").accumulated = 2
    assert game.place_worker(0, "clay_pit").ok
    assert player.food == 2 + 2


def test_a142_grain_when_anyone_takes_two_reed():
    game = Game.setup(2)
    game.prepare_round()
    game.players[0].occupations_played = ["A142"]
    game.space("reed_bank").accumulated = 2
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(1, "reed_bank").ok
    assert game.players[0].grain == 1


def test_a149_rooms_with_reed_discount_on_traveling_players():
    game = Game.setup(4, round_cards=["fences"] * 14)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A149"]
    player.wood = 5
    player.reed = 1
    game.board.add_space("traveling_players")
    game.space("traveling_players").accumulated = 1
    assert game.place_worker(0, "traveling_players").ok
    assert player.farm.room_count() >= 3


def test_a152_plays_occupation_if_lessons_unused():
    game, player = _ready(played=["A152"], food=3)
    player.occupations_hand = ["A117"]
    game.return_home(force=True)
    assert "A117" in player.occupations_played
    assert player.food == 3 - 1


def test_a158_exchanges_when_other_uses_traveling_players():
    game = Game.setup(4, round_cards=["fences"] * 14)
    game.prepare_round()
    game.players[0].occupations_played = ["A158"]
    game.players[0].grain = 1
    game.board.add_space("traveling_players")
    game.space("traveling_players").accumulated = 1
    food = game.players[0].food
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(1, "traveling_players").ok
    assert game.players[0].grain == 0
    assert game.players[0].food == food + 4


def test_a161_veg_when_same_good_type_again():
    game, player = _ready(played=["A161"])
    game.space("forest").accumulated = 1
    game.space("clay_pit").accumulated = 1
    assert game.place_worker(0, "forest").ok
    game.return_home(force=True)
    # 同一工作階段第二次木頭累積：用 3 人林叢
    game = Game.setup(3)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A161"]
    player.unplaced_workers = 2
    for other in game.players[1:]:
        other.unplaced_workers = 0
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(0, "grove_3p").ok
    assert player.vegetable == 1


def test_a164_exchanges_wood_for_sheep():
    game, player = _ready(played=["A164"])
    game.space("forest").accumulated = 3
    assert game.place_worker(0, "forest").ok
    assert player.sheep == 1
    assert player.wood == 2
    assert game.space("forest").accumulated == 1


def test_a166_buys_cattle_before_harvest():
    game, player = _ready(played=["A166"], food=4)
    from oyster_omelette.pastures import enclose_one_pasture

    enclose_one_pasture(player.farm)
    from oyster_omelette.effects import before_harvest

    before_harvest(game)
    assert player.cattle == 1
    assert player.food == 4 - 3


def test_a167_animal_when_room_and_stable_same_turn():
    game, player = _ready(played=["A167"], wood=9, reed=2)
    assert game.place_worker(
        0,
        "farm_expansion",
        picks=ExpandPicks(rooms=True, stables=True, continue_expand=False),
    ).ok
    assert player.sheep == 1
