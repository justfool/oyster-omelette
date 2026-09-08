"""繁殖紀錄：要比餵食後、繁殖前的數量，煮羊生回也要寫繁殖。"""

from oyster_omelette.game import Game
from oyster_omelette.game_log import harvest_summary_text
from oyster_omelette.pastures import enclose_one_pasture


def _texts(game: Game) -> list[str]:
    return [entry.text for entry in game.log]


def _harvest_ready() -> Game:
    game = Game.setup(1)
    game.round = 4
    game.work_phase = False
    game.harvested = False
    return game


def test_cook_sheep_then_breed_back_still_logs_breed():
    game = _harvest_ready()
    player = game.players[0]
    enclose_one_pasture(player.farm)
    player.sheep = 3
    player.has_fireplace = True
    player.food = 2
    game.harvest()
    assert player.sheep == 3
    texts = _texts(game)
    assert any("繁殖" in text and "綿羊" in text for text in texts)
    assert "繁殖" in harvest_summary_text(game)


def test_breed_without_cooking_still_logs_breed():
    game = _harvest_ready()
    player = game.players[0]
    enclose_one_pasture(player.farm)
    player.sheep = 2
    player.food = 4
    game.harvest()
    assert player.sheep == 3
    assert any("繁殖" in text for text in _texts(game))


def test_cook_only_pet_sheep_does_not_log_breed():
    game = _harvest_ready()
    player = game.players[0]
    player.sheep = 1
    player.has_fireplace = True
    player.food = 2
    game.harvest()
    assert player.sheep == 0
    assert not any("繁殖" in text for text in _texts(game))
