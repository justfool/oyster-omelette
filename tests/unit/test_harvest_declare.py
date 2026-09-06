"""收成：每位玩家先宣告自動或手動，全部到齊才真正收成。"""

from oyster_omelette.game import Game
from oyster_omelette.harvest import FeedPlan


def _home_on_harvest() -> Game:
    game = Game.setup(2)
    while game.round < 3:
        game.prepare_round()
        game.return_home(force=True)
    game.prepare_round()
    game.return_home(force=True)
    return game


def test_first_player_declare_does_not_harvest_yet():
    game = _home_on_harvest()
    result = game.declare_harvest(0)
    assert result.ok
    assert not game.harvested
    assert 0 in game.harvest_ready
    assert 1 not in game.harvest_ready


def test_last_player_declare_runs_harvest():
    game = _home_on_harvest()
    game.players[0].food = 4
    game.players[1].food = 0
    game.players[1].grain = 4
    assert game.declare_harvest(0).ok
    result = game.declare_harvest(
        1, feed=FeedPlan(grain=0, vegetable=0, sheep=0, wild_boar=0, cattle=0)
    )
    assert result.ok
    assert game.harvested
    assert game.players[1].grain == 4
    assert game.players[1].begging == 4
    assert game.harvest_ready == set()
