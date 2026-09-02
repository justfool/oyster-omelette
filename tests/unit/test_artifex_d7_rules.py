"""Artifex 難度 7 卡效。"""

from oyster_omelette.animals import remaining_for
from oyster_omelette.cards import can_play_minor, play_minor, play_occupation
from oyster_omelette.effects import extra_family_rooms, family_room_capacity
from oyster_omelette.farmyard import CellKind, empty_fields, place_field
from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_one_pasture
from oyster_omelette.picks import FieldPicks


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


def test_a010_only_from_major_and_blocks_renovate():
    game, player = _ready(wood=2, reed=1)
    player.minors_hand = ["A010"]
    game.acting_space_id = "meeting_place"
    assert not can_play_minor(player, "A010", game)
    game.acting_space_id = "major_or_minor"
    assert can_play_minor(player, "A010", game)
    play_minor(player, "A010", game)
    assert extra_family_rooms(player) == 1
    assert player.cannot_renovate


def test_a011_boar_on_unplanted_fields():
    game, player = _ready()
    place_field(player.farm, 0, 2)
    assert empty_fields(player.farm)
    _play_min(game, player, "A011")
    assert player.wild_boar == 1
    assert remaining_for(player, "wild_boar") >= 1


def test_a022_extra_worker_on_marked_round():
    game, player = _ready(food=2)
    # 沒用圍籬：15 格；回合 1+15 超過 14。先圍一塊讓剩餘 11，標第 12 回合。
    enclose_one_pasture(player.farm)
    leftover = 15 - player.farm.fences.used()
    _play_min(game, player, "A022")
    target = game.round + leftover
    game.round = target - 1
    game.prepare_round()
    assert player.unplaced_workers == player.family_size() + 1


def test_a025_can_share_first_non_accum_space():
    game = Game.setup(2)
    game.prepare_round()
    game.players[0].minors_played = ["A025"]
    assert game.place_worker(0, "day_laborer").ok
    game.players[1].unplaced_workers = 0
    game.players[0].unplaced_workers = 1
    game._turn_from = 0
    game.current_player_index = 0
    assert game.place_worker(0, "day_laborer").ok


def test_a028_pays_occupation_with_wood_on_occupied_lessons():
    game = Game.setup(2)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A028"]
    player.occupations_played = ["A121"]
    player.wood = 1
    player.food = 0
    player.occupations_hand = ["A099"]
    game.space("lessons").occupant = 1
    assert game.place_worker(0, "lessons").ok
    assert "A099" in player.occupations_played
    assert player.wood == 0


def test_a084_breeds_with_field_grain_on_non_harvest():
    game, player = _ready(minors=["A084"], sheep=2)
    enclose_one_pasture(player.farm)
    enclose_one_pasture(player.farm)
    place_field(player.farm, 0, 2)
    player.farm.cell(0, 2).crop = "grain"
    player.farm.cell(0, 2).crop_count = 1
    game.return_home(force=True)
    assert player.sheep == 3
    assert player.farm.cell(0, 2).crop_count == 0


def test_a085_extra_room_when_clay_room_touches_field_and_pasture():
    game, player = _ready(played=["A085"])
    player.farm.cell(0, 0).kind = CellKind.CLAY_ROOM
    player.farm.cell(1, 0).kind = CellKind.CLAY_ROOM
    place_field(player.farm, 1, 1)
    from oyster_omelette.pastures import enclose_pasture_at

    enclose_pasture_at(player.farm, 2, 0)
    assert extra_family_rooms(player) == 1
    assert family_room_capacity(player) == 3


def test_a094_keeps_turn_when_declining_sow():
    game = Game.setup(1, round_cards=["sow_and_or_bake"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A094"]
    player.majors = ["fireplace_2"]
    player.has_fireplace = True
    player.grain = 1
    player.unplaced_workers = 1
    assert game.place_worker(0, "sow_and_or_bake", picks=FieldPicks(sow=False, bake=True)).ok
    assert player.unplaced_workers == 1
    assert game.whose_turn() == 0


def test_a127_room_until_round_nine_then_leaves_if_no_space():
    game, player = _ready(played=["A127"])
    assert extra_family_rooms(player) == 1
    player.family_members = 3
    game.round = 9
    game.return_home(force=True)
    assert "A127" not in player.occupations_played
    assert player.family_size() == 2


def test_a148_holds_sheep_per_completed_harvest():
    game, player = _ready(played=["A148"])
    game.last_harvest_round = 4
    player.wild_boar = 1
    assert remaining_for(player, "sheep") >= 1


def test_a162_gap_space_when_forest_and_clay_occupied():
    game = Game.setup(2)
    game.prepare_round()
    game.players[0].occupations_played = ["A162"]
    game.players[1].unplaced_workers = 0
    game.players[0].unplaced_workers = 2
    assert game.place_worker(0, "forest").ok
    game.players[1].unplaced_workers = 1
    game._turn_from = 1
    game.current_player_index = 1
    assert game.place_worker(1, "clay_pit").ok
    assert game.space("A162") is not None
    game.players[0].unplaced_workers = 1
    game._turn_from = 0
    game.current_player_index = 0
    clay = game.players[0].clay
    wood = game.players[0].wood
    assert game.place_worker(0, "A162").ok
    assert game.players[0].clay == clay + 2
    assert game.players[0].wood == wood + 3
