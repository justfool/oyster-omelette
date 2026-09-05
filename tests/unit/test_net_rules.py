"""本機 WebSocket：多個 Client 連同一局 GameServer。"""

from oyster_omelette.game import Game
from oyster_omelette.net import LocalWsServer, RemoteGameClient
from oyster_omelette.session import GameServer, Intent


def _start(
    player_count: int = 2, reserved: set[str] | None = None
) -> tuple[Game, GameServer, LocalWsServer]:
    game = Game.setup(player_count)
    server = GameServer(game)
    net = LocalWsServer(server, host="127.0.0.1", port=0, reserved=reserved or set())
    net.start()
    return game, server, net


def test_two_clients_place_and_other_sees_it():
    game, server, net = _start()
    try:
        prep = server.apply(
            Intent(player_id="0", name="prepare_round", params={}, client_req_id="prep")
        )
        assert prep.ok
        p1 = RemoteGameClient.connect(net.url, "0")
        p2 = RemoteGameClient.connect(net.url, "1")
        food_before = game.players[0].food
        result = p1.submit("place_worker", {"space_id": "day_laborer"})
        assert result.ok
        view = p2.view()
        assert view.game is not None
        assert view.game.players[0].food == food_before + 2
        assert view.game.space("day_laborer").occupant == 0
        assert view.current_player_id == "1"
        p1.close()
        p2.close()
    finally:
        net.close()


def test_remote_rejects_not_your_turn():
    _game, server, net = _start()
    try:
        server.apply(Intent(player_id="0", name="prepare_round", params={}, client_req_id="prep"))
        p2 = RemoteGameClient.connect(net.url, "1")
        result = p2.submit("place_worker", {"space_id": "forest"})
        assert not result.ok
        assert result.error_code == "not_your_turn"
        assert server.engine.space("forest").occupant is None
        p2.close()
    finally:
        net.close()


def test_remote_view_hides_opponent_hands_and_upcoming_cards():
    game, _server, net = _start()
    try:
        p2_jobs = list(game.players[1].occupations_hand)
        assert p2_jobs
        assert game.remaining_round_cards
        p1 = RemoteGameClient.connect(net.url, "0")
        view = p1.view()
        assert view.game is not None
        assert view.game.players[0].occupations_hand == game.players[0].occupations_hand
        assert view.game.players[1].occupations_hand == []
        assert view.game.players[1].minors_hand == []
        assert all(card == "" for card in view.game.remaining_round_cards)
        assert len(view.game.remaining_round_cards) == len(game.remaining_round_cards)
        assert game.players[1].occupations_hand == p2_jobs
        p1.close()
    finally:
        net.close()


def test_seat_taken_is_rejected():
    _game, _server, net = _start()
    try:
        p1 = RemoteGameClient.connect(net.url, "0")
        try:
            RemoteGameClient.connect(net.url, "0")
            raise AssertionError("不該搶到已佔座位")
        except ValueError as err:
            assert "seat_taken" in str(err)
        p1.close()
    finally:
        net.close()


def test_four_seats_can_join_a_four_player_game():
    _game, _server, net = _start(player_count=4)
    try:
        clients = [RemoteGameClient.connect(net.url, str(seat)) for seat in range(4)]
        assert [client.player_id for client in clients] == ["0", "1", "2", "3"]
        try:
            RemoteGameClient.connect(net.url, "0")
            raise AssertionError("第五個不該再佔座位")
        except ValueError as err:
            assert "seat_taken" in str(err)
        for client in clients:
            client.close()
    finally:
        net.close()


def test_host_app_opens_websocket_and_second_seat_can_join():
    from oyster_omelette.tui.app import OysterOmeletteApp

    app = OysterOmeletteApp(host=True, player_count=2, port=0)
    try:
        assert app._net_server is not None
        assert app._fixed_seat == 0
        joiner = RemoteGameClient.connect(app._net_server.url, "1")
        assert joiner.player_id == "1"
        result = app._client().submit("prepare_round", {})
        assert result.ok
        view = joiner.view()
        assert view.game is not None
        assert view.game.round == 1
        joiner.close()
    finally:
        if app._net_server is not None:
            app._net_server.close()


def test_host_reserved_seat_cannot_be_stolen():
    _game, _server, net = _start(reserved={"0"})
    try:
        try:
            RemoteGameClient.connect(net.url, "0")
            raise AssertionError("不該搶走主機座位")
        except ValueError as err:
            assert "seat_taken" in str(err)
        p2 = RemoteGameClient.connect(net.url, "1")
        assert p2.player_id == "1"
        p2.close()
    finally:
        net.close()
