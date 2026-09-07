"""指定牧場時總數等於格上合計；grant 動物也走住房。"""

from oyster_omelette.animals import house_animals, remaining_for
from oyster_omelette.farmyard import starting_farmyard
from oyster_omelette.game import Game, Player
from oyster_omelette.pastures import enclose_shape
from oyster_omelette.picks import ExpandPicks


def _on_farm(player, kind: str) -> int:
    total = 0
    for row in player.farm.cells:
        for cell in row:
            if cell.animal == kind:
                total += cell.animal_count
    return total


def _two_pastures():
    farm = starting_farmyard()
    enclose_shape(farm, {(0, 1)})
    enclose_shape(farm, {(0, 2), (0, 3)})
    player = Player(farm=farm, food=2, is_start_player=True)
    player.sheep = 2
    return player


def test_specified_small_pasture_keeps_cattle_equal_to_cells():
    player = _two_pastures()
    house_animals(player, "cattle", 4, place=(0, 1))
    assert player.cattle == 3
    assert _on_farm(player, "cattle") == 3
    assert player.sheep == 2
    assert _on_farm(player, "sheep") == 2
    assert not (player.cattle == 4 and _on_farm(player, "cattle") == 3)


def test_b166_cattle_need_housing_when_pet_is_sheep():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["B166"]
    player.food = 3
    house_animals(player, "sheep", 1)
    assert game.place_worker(0, "grain_seeds").ok
    assert player.cattle == 0
    assert _on_farm(player, "cattle") == 0
    assert player.sheep == 1
    assert _on_farm(player, "sheep") == 1
    assert player.food == 2


def test_b166_buy_cattle_on_empty_farm():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["B166"]
    player.food = 3
    assert game.place_worker(0, "grain_seeds").ok
    assert player.cattle == 1
    assert player.food == 2


def test_a167_sheep_are_on_cells():
    game = Game.setup(1, round_cards=["farm_expansion"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A167"]
    player.wood = 7
    player.reed = 2
    assert game.place_worker(
        0,
        "farm_expansion",
        picks=ExpandPicks(rooms=True, stables=True),
    ).ok
    assert player.sheep == 1
    assert _on_farm(player, "sheep") == 1


def test_remaining_for_prefer_cell_matches_sync_capacity():
    player = _two_pastures()
    room = remaining_for(player, "cattle", prefer_cell=(0, 1), prefer_kind="cattle")
    assert room != 4
    assert room == 3
