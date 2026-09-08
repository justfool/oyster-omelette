"""A168 上課後可選羊／野豬／牛。"""

from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_one_pasture
from oyster_omelette.picks import CardPicks


def _ready():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A168"]
    enclose_one_pasture(player.farm)
    return game, player


def test_a168_default_still_gets_free_sheep():
    game, player = _ready()
    player.sheep = 0
    assert game.place_worker(0, "lessons").ok
    assert player.sheep == 1


def test_a168_can_pay_one_food_for_boar():
    game, player = _ready()
    player.food = 2
    player.wild_boar = 0
    assert game.place_worker(0, "lessons", picks=CardPicks(buy_animal="wild_boar")).ok
    assert player.wild_boar == 1
    assert player.sheep == 0
    assert player.food == 0


def test_a168_can_pay_two_food_for_cattle():
    game, player = _ready()
    player.food = 3
    player.cattle = 0
    assert game.place_worker(0, "lessons", picks=CardPicks(buy_animal="cattle")).ok
    assert player.cattle == 1
    assert player.food == 0
