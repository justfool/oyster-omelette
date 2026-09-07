"""熱座正常階段守門：工作中不能收成、收成回合未收成不能準備。"""

from oyster_omelette.game import Game
from oyster_omelette.session import GameClient, GameServer


def _hotseat(player_count: int = 1) -> tuple[Game, GameClient]:
    game = Game.setup(player_count)
    client = GameClient(GameServer(game), "0")
    return game, client


def _to_round_after_home(game: Game, round_number: int) -> None:
    while game.round < round_number:
        game.prepare_round()
        game.return_home(force=True)


def test_harvest_during_work_phase_is_rejected():
    game, client = _hotseat()
    assert client.submit("prepare_round").ok
    food = game.players[0].food
    result = client.submit("harvest")
    assert not result.ok
    assert result.error_code == "not_work_phase"
    assert game.work_phase
    assert not game.harvested
    assert game.players[0].food == food


def test_prepare_on_harvest_round_without_harvest_is_rejected():
    game, client = _hotseat()
    _to_round_after_home(game, 4)
    result = client.submit("prepare_round")
    assert not result.ok
    assert result.error_code == "need_harvest"
    assert game.round == 4


def test_harvest_then_prepare_advances_from_round_4():
    game, client = _hotseat()
    _to_round_after_home(game, 4)
    assert client.submit("harvest").ok
    result = client.submit("prepare_round")
    assert result.ok
    assert game.round == 5


def test_harvest_on_non_harvest_round_is_rejected():
    game, client = _hotseat()
    assert client.submit("prepare_round").ok
    assert client.submit("return_home", {"force": True}).ok
    result = client.submit("harvest")
    assert not result.ok
    assert result.error_code == "not_harvest_round"
    assert game.round == 1


def test_game_harvest_still_runs_during_round_1_work():
    game = Game.setup(1)
    game.prepare_round()
    assert game.round == 1
    assert game.work_phase
    game.harvest()
    assert game.harvested
    assert game.players[0].food == 0
    assert game.players[0].begging == 2
