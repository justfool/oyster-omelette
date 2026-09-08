"""A144 別人達標也發獎、只發一次、不追溯。"""

from oyster_omelette.cards import play_occupation
from oyster_omelette.farmyard import place_field
from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_one_pasture, pasture_count


def _ready():
    game = Game.setup(2, round_cards=["fences"] * 14)
    game.prepare_round()
    holder = game.players[0]
    holder.occupations_played = ["A144"]
    holder.goods_piles["A144"] = {"reed": 3, "clay": 4}
    return game, holder, game.players[1]


def test_a144_other_player_gets_reed_at_three_pastures():
    game, holder, other = _ready()
    enclose_one_pasture(other.farm)
    enclose_one_pasture(other.farm)
    other.wood = 20
    assert game.place_worker(0, "day_laborer").ok
    assert game.place_worker(1, "fences").ok
    assert other.reed == 3
    assert holder.goods_piles["A144"]["reed"] == 0
    assert holder.reed == 0


def test_a144_holder_gets_reed_at_three_pastures():
    game, holder, _other = _ready()
    enclose_one_pasture(holder.farm)
    enclose_one_pasture(holder.farm)
    enclose_one_pasture(holder.farm)
    from oyster_omelette.effects import after_fence

    after_fence(game, holder, set())
    assert holder.reed == 3
    assert holder.goods_piles["A144"]["reed"] == 0


def test_a144_reed_only_once():
    game, holder, _other = _ready()
    enclose_one_pasture(holder.farm)
    enclose_one_pasture(holder.farm)
    enclose_one_pasture(holder.farm)
    from oyster_omelette.effects import after_fence

    after_fence(game, holder, set())
    assert holder.reed == 3
    enclose_one_pasture(holder.farm)
    after_fence(game, holder, set())
    assert holder.reed == 3
    assert holder.goods_piles["A144"]["reed"] == 0


def test_a144_not_retroactive():
    game = Game.setup(2, round_cards=["fences"] * 14)
    game.prepare_round()
    holder = game.players[0]
    enclose_one_pasture(holder.farm)
    enclose_one_pasture(holder.farm)
    enclose_one_pasture(holder.farm)
    assert pasture_count(holder.farm) == 3
    holder.occupations_hand.append("A144")
    play_occupation(holder, "A144", game)
    assert holder.reed == 0
    assert holder.goods_piles["A144"]["reed"] == 3
    enclose_one_pasture(holder.farm)
    from oyster_omelette.effects import after_fence

    after_fence(game, holder, set())
    assert holder.reed == 3
    assert holder.goods_piles["A144"]["reed"] == 0


def test_a144_other_player_gets_clay_at_five_fields():
    game, holder, other = _ready()
    for col in (1, 2, 3, 4):
        place_field(other.farm, 0, col)
    assert other.farm.field_count() == 4
    assert game.place_worker(0, "day_laborer").ok
    assert game.place_worker(1, "farmland").ok
    assert other.farm.field_count() == 5
    assert other.clay == 4
    assert holder.goods_piles["A144"]["clay"] == 0
    assert holder.clay == 0
