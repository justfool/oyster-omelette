"""Artifex 難度 6 卡效。"""

from oyster_omelette.cards import play_minor, play_occupation
from oyster_omelette.farmyard import CellKind, first_legal_room, place_field, place_room
from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_one_pasture
from oyster_omelette.picks import ExpandPicks, FieldPicks


def _ready(played=None, minors=None, round_cards=None, players=1, **goods):
    kwargs = {}
    if round_cards is not None:
        kwargs["round_cards"] = round_cards
    game = Game.setup(players, **kwargs)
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


def test_a018_plows_two_extra_with_first_person():
    game, player = _ready(minors=["A018"], played=["A117", "A121"])
    assert game.place_worker(0, "farmland").ok
    assert player.farm.field_count() == 3
    assert game.place_worker(0, "day_laborer").ok
    game.return_home(force=True)
    game.prepare_round()
    fields = player.farm.field_count()
    assert game.place_worker(0, "farmland").ok
    assert player.farm.field_count() == fields + 1


def test_a021_grows_when_rooms_already_exceed_people():
    game, player = _ready(minors=["A021"], played=["A117"], wood=5, reed=2)
    spot = first_legal_room(player.farm)
    place_room(player.farm, *spot)
    assert player.farm.room_count() == 3
    assert player.family_size() == 2
    food = player.food
    assert game.place_worker(
        0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=False, continue_expand=False)
    ).ok
    assert player.family_size() == 3
    assert player.food == food + 1


def test_a023_improvement_spending_stone_after_quarry():
    game, player = _ready(
        minors=["A023"], clay=3, stone=1, round_cards=["western_quarry"] + ["fences"] * 13
    )
    assert game.place_worker(0, "western_quarry").ok
    assert "clay_oven" in player.majors
    assert player.clay == 0


def test_a029_pays_grain_for_point_and_feeds_others():
    game = Game.setup(2)
    game.prepare_round()
    game.players[0].minors_played = ["A029"]
    game.players[0].occupations_played = ["A117", "A121"]
    game.players[0].grain = 1
    other_food = game.players[1].food
    game.return_home(force=True)
    assert game.players[0].bonus_points == 1
    assert game.players[0].grain == 0
    assert game.players[1].food == other_food + 1


def test_a035_points_for_newborns_from_fishing():
    game, player = _ready(minors=["A035"], played=["A117", "A121"])
    player.newborns_this_round = 1
    game.space("fishing").occupant = 0
    game.return_home(force=True)
    assert player.bonus_points == 2


def test_a039_chapel_is_an_action_space():
    game, player = _ready(played=["A117", "A121"], wood=3, clay=2)
    _play_min(game, player, "A039")
    assert game.space("A039") is not None
    assert game.place_worker(0, "A039").ok
    assert player.bonus_points == 3


def test_a040_clay_on_unused_then_food_when_used():
    game, player = _ready(wood=5, reed=2)
    from oyster_omelette.card_effects import A040_after_play

    player.minors_played = ["A040"]
    A040_after_play(game, player)
    food = player.food
    assert game.place_worker(
        0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=False, continue_expand=False)
    ).ok
    assert player.food == food + 2


def test_a058_exchanges_field_veg_on_round_eight():
    game, player = _ready(minors=["A058"])
    place_field(player.farm, 0, 2)
    player.farm.cell(0, 2).crop = "vegetable"
    player.farm.cell(0, 2).crop_count = 2
    game.round = 8
    game.return_home(force=True)
    assert player.farm.cell(0, 2).crop_count == 1
    assert player.food == 2 + 3
    assert player.bonus_points == 1


def test_a081_stores_then_releases_on_round_seven():
    game, player = _ready(minors=["A081"])
    assert game.place_worker(0, "clay_pit").ok
    assert player.goods_piles.get("A081", {}).get("wood", 0) == 1
    game.round = 6
    game.prepare_round()
    assert player.wood >= 1


def test_a082_takes_from_fat_pile_after_action():
    game, player = _ready(minors=["A082"], played=["A117", "A121", "A099"])
    game.space("clay_pit").accumulated = 4
    clay = player.clay
    assert game.place_worker(0, "day_laborer").ok
    assert player.clay == clay + 1
    assert game.space("clay_pit").accumulated == 3


def test_a113_puts_veg_under_thick_grain():
    game, player = _ready(played=["A113"])
    place_field(player.farm, 0, 2)
    player.farm.cell(0, 2).crop = "grain"
    player.farm.cell(0, 2).crop_count = 3
    player.occupations_hand = ["A117"]
    assert game.place_worker(0, "lessons").ok
    assert player.farm.cell(0, 2).under_veg == 1


def test_a128_builds_discounted_clay_room_when_other_takes_reed():
    game = Game.setup(3)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A128"]
    player.farm.cell(0, 0).kind = CellKind.CLAY_ROOM
    player.farm.cell(1, 0).kind = CellKind.CLAY_ROOM
    player.clay = 4
    player.reed = 2
    player.unplaced_workers = 1
    game.players[1].unplaced_workers = 0
    game.players[2].unplaced_workers = 0
    assert game.place_worker(0, "forest").ok
    game.players[1].unplaced_workers = 1
    game._turn_from = 1
    game.current_player_index = 1
    assert game.place_worker(1, "reed_bank").ok
    assert player.farm.room_count() == 3
    assert player.clay == 0


def test_a132_gives_grain_before_other_sows():
    game = Game.setup(3, round_cards=["sow_and_or_bake"] + ["fences"] * 13)
    game.prepare_round()
    game.players[0].occupations_played = ["A132"]
    game.players[0].grain = 1
    place_field(game.players[1].farm, 0, 2)
    game.players[1].grain = 1
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(1, "sow_and_or_bake", picks=FieldPicks(sow=True, bake=False)).ok
    assert game.players[0].grain == 0
    assert game.players[0].bonus_points == 1
    assert game.players[1].grain == 1


def test_a135_wood_on_play_and_shared_animal_score():
    game, player = _ready()
    _play_occ(game, player, "A135")
    assert player.wood == 4
    player.sheep = 3
    player.wild_boar = 3
    player.cattle = 3
    from oyster_omelette.effects import shared_bonus_on_score

    assert shared_bonus_on_score(player) == 3


def test_a136_shared_building_score():
    game, player = _ready()
    _play_occ(game, player, "A136")
    assert player.wood == 4
    player.wood = 2
    player.clay = 2
    player.reed = 2
    player.stone = 2
    from oyster_omelette.effects import shared_bonus_on_score

    assert shared_bonus_on_score(player) == 3


def test_a144_gives_reed_at_three_pastures():
    game, player = _ready(played=["A144"], wood=20)
    player.goods_piles["A144"] = {"reed": 3, "clay": 4}
    enclose_one_pasture(player.farm)
    enclose_one_pasture(player.farm)
    enclose_one_pasture(player.farm)
    from oyster_omelette.effects import after_fence

    after_fence(game, player, set())
    assert player.reed == 3


def test_a150_builds_room_when_other_uses_traveling_players():
    game = Game.setup(4, round_cards=["fences"] * 14)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A150"]
    player.wood = 5
    player.reed = 2
    game.board.add_space("traveling_players")
    game.space("traveling_players").accumulated = 1
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(1, "traveling_players").ok
    assert player.farm.room_count() >= 3


def test_a151_uses_the_only_empty_early_round_space():
    game, player = _ready(played=["A151"], round_cards=["sheep"] + ["fences"] * 13)
    game.board.revealed_round_cards = ["fences", "major_or_minor", "sheep", "sow_and_or_bake"]
    for sid in ("fences", "major_or_minor", "sow_and_or_bake"):
        game.board.add_space(sid)
        game.space(sid).occupant = 1
    game.space("sheep").accumulated = 1
    game.space("sheep").occupant = None
    from oyster_omelette.effects import before_return_home

    before_return_home(game)
    assert player.sheep == 1


def test_a154_gives_grain_for_point_on_food_space():
    game = Game.setup(2)
    game.prepare_round()
    game.players[0].occupations_played = ["A154"]
    game.players[0].grain = 1
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(1, "fishing").ok
    assert game.players[0].grain == 0
    assert game.players[0].bonus_points == 1
    assert game.players[1].grain == 1


def test_a156_buys_the_same_good_when_other_takes_it():
    game = Game.setup(2)
    game.prepare_round()
    game.players[0].occupations_played = ["A156"]
    food = game.players[0].food
    game.space("reed_bank").accumulated = 1
    assert game.place_worker(0, "forest").ok
    assert game.place_worker(1, "reed_bank").ok
    assert game.players[0].reed == 1
    assert game.players[0].food == food - 1
    assert game.players[1].food == 3 + 1


def test_a159_gives_wood_for_food_when_other_fishes():
    game = Game.setup(2)
    game.prepare_round()
    game.players[0].occupations_played = ["A159"]
    game.players[0].wood = 1
    food = game.players[0].food
    assert game.place_worker(0, "grain_seeds").ok
    assert game.place_worker(1, "fishing").ok
    assert game.players[0].wood == 0
    assert game.players[0].food == food + 2
