"""收成 skip_cards 按玩家索引保存。"""

from oyster_omelette.game import Game
from oyster_omelette.session import GameClient, GameServer


def _hotseat(player_count: int) -> tuple[Game, list[GameClient]]:
    game = Game.setup(player_count)
    server = GameServer(game)
    clients = [GameClient(server, str(index)) for index in range(player_count)]
    return game, clients


def _to_round_after_home(game: Game, round_number: int) -> None:
    while game.round < round_number:
        game.prepare_round()
        game.return_home(force=True)


def _a061_baker(game: Game, index: int) -> None:
    player = game.players[index]
    player.minors_played = ["A061"]
    player.majors = ["clay_oven"]
    player.grain = 1
    player.food = 4


def test_two_player_first_skip_a061_keeps_grain():
    game, clients = _hotseat(2)
    _to_round_after_home(game, 4)
    assert game.work_phase is False
    _a061_baker(game, 0)
    game.players[1].food = 4
    assert clients[0].submit("harvest_choice", {"skip_cards": ["A061"]}).ok
    assert clients[1].submit("harvest_choice").ok
    assert game.harvested
    assert game.players[0].grain == 1


def test_solo_skip_a061_keeps_grain():
    game, clients = _hotseat(1)
    _to_round_after_home(game, 4)
    assert game.work_phase is False
    _a061_baker(game, 0)
    assert clients[0].submit("harvest_choice", {"skip_cards": ["A061"]}).ok
    assert game.harvested
    assert game.players[0].grain == 1


def test_redeclare_last_skip_plan_wins():
    game, clients = _hotseat(2)
    _to_round_after_home(game, 4)
    _a061_baker(game, 0)
    game.players[1].food = 4
    assert clients[0].submit("harvest_choice", {"skip_cards": ["A061"]}).ok
    assert clients[0].submit("harvest_choice").ok
    assert not game.harvested
    assert game.skip_plans[0] == set()
    assert clients[1].submit("harvest_choice").ok
    assert game.harvested
    assert game.players[0].grain == 0


def test_skip_plans_cleared_after_harvest():
    game, clients = _hotseat(2)
    _to_round_after_home(game, 4)
    _a061_baker(game, 0)
    game.players[1].food = 4
    assert clients[0].submit("harvest_choice", {"skip_cards": ["A061"]}).ok
    assert clients[1].submit("harvest_choice").ok
    assert game.harvested
    assert game.skip_plans == {}
    game.players[0].grain = 1
    game.players[0].food = 4
    game.players[1].food = 4
    while game.round < 7:
        game.prepare_round()
        game.return_home(force=True)
    assert clients[0].submit("harvest_choice").ok
    assert clients[1].submit("harvest_choice").ok
    assert game.harvested
    assert game.skip_plans == {}
    assert game.players[0].grain == 0
