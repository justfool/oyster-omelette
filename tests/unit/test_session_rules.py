"""熱座 Session：Client 送 Intent、Server 跑引擎、View 過濾隱藏手牌。"""

from oyster_omelette.game import Game
from oyster_omelette.session import (
    GameClient,
    GameServer,
    Intent,
    Result,
    View,
    game_from_dict,
    game_to_dict,
)


def _prepared_server() -> tuple[Game, GameServer]:
    game = Game.setup(2)
    server = GameServer(game)
    result = server.apply(
        Intent(player_id="0", name="prepare_round", params={}, client_req_id="prep")
    )
    assert result.ok
    return game, server


def test_intent_result_view_round_trip_as_dict():
    intent = Intent(
        player_id="0",
        name="place_worker",
        params={"space_id": "forest"},
        client_req_id="req-1",
        expected_version=3,
    )
    restored = Intent.from_dict(intent.to_dict())
    assert restored == intent

    result = Result(client_req_id="req-1", ok=True, version=4)
    assert Result.from_dict(result.to_dict()) == result

    game = Game.setup(2)
    view = GameServer(game).view_for("0")
    data = view.to_dict()
    assert data["player_id"] == "0"
    assert data["version"] == 0
    assert "current_player_id" in data
    restored_view = View.from_dict(data)
    assert restored_view.player_id == "0"
    assert restored_view.game is not None
    assert restored_view.game.players[0].food == game.players[0].food
    assert restored_view.game.players[1].occupations_hand == []


def test_legal_place_succeeds_and_bumps_version():
    game, server = _prepared_server()
    assert server.version == 1
    food_before = game.players[0].food
    client = GameClient(server, "0")
    result = client.submit("place_worker", {"space_id": "day_laborer"})
    assert result.ok
    assert result.version == 2
    assert server.version == 2
    assert game.players[0].food == food_before + 2
    assert game.space("day_laborer").occupant == 0


def test_illegal_place_fails_and_does_not_change_state():
    game, server = _prepared_server()
    version = server.version
    pile = game.space("forest").accumulated
    client = GameClient(server, "0")
    result = client.submit("place_worker", {"space_id": "no_such_space"})
    assert not result.ok
    assert result.error_code == "unknown_space"
    assert server.version == version
    assert game.space("forest").accumulated == pile
    assert game.space("forest").occupant is None


def test_not_your_turn_is_rejected():
    game, server = _prepared_server()
    version = server.version
    p2 = GameClient(server, "1")
    result = p2.submit("place_worker", {"space_id": "forest"})
    assert not result.ok
    assert result.error_code == "not_your_turn"
    assert server.version == version
    assert game.space("forest").occupant is None


def test_view_for_hides_opponent_hands():
    game = Game.setup(2)
    p1_jobs = list(game.players[0].occupations_hand)
    p2_jobs = list(game.players[1].occupations_hand)
    p2_minors = list(game.players[1].minors_hand)
    assert p2_jobs
    assert p2_minors
    server = GameServer(game)
    view = server.view_for("0")
    assert view.player_id == "0"
    assert view.game.players[0].occupations_hand == p1_jobs
    assert view.game.players[1].occupations_hand == []
    assert view.game.players[1].minors_hand == []
    data = view.to_dict()
    assert data["players"][0]["occupations_hand"] == p1_jobs
    assert data["players"][1]["occupations_hand"] == []
    assert data["players"][1]["minors_hand"] == []
    assert game.players[1].occupations_hand == p2_jobs
    assert game.players[1].minors_hand == p2_minors


def test_stale_expected_version_is_rejected():
    _game, server = _prepared_server()
    client = GameClient(server, "0")
    first = client.submit("place_worker", {"space_id": "forest"})
    assert first.ok
    wood = server.engine.players[0].wood
    result = client.submit("place_worker", {"space_id": "clay_pit"}, expected_version=0)
    assert not result.ok
    assert result.error_code == "stale_version"
    assert server.engine.players[0].wood == wood
    assert server.engine.space("clay_pit").occupant is None


def test_client_view_matches_server_seat():
    game, server = _prepared_server()
    p1 = GameClient(server, "0")
    p2 = GameClient(server, "1")
    assert p1.view().player_id == "0"
    assert p2.view().player_id == "1"
    assert p1.view().current_player_id == "0"
    assert server.current_player_id() == "0"
    p1.submit("place_worker", {"space_id": "day_laborer"})
    assert p2.view().current_player_id == "1"
    assert p2.view().game.players[0].occupations_hand == []


def test_game_snapshot_round_trip_keeps_board_and_farm():
    game = Game.setup(2)
    game.prepare_round()
    assert game.place_worker(0, "forest").ok
    game.players[0].wood = 9
    blob = game_to_dict(game)
    copy = game_from_dict(blob)
    assert copy.players[0].wood == 9
    assert copy.players[0].food == game.players[0].food
    assert copy.space("forest").occupant == 0
    assert copy.space("forest").accumulated == 0
    assert copy.round == 1
    assert copy.work_phase
    assert copy.players[0].farm.cell(0, 0).kind.value == "wood_room"
    assert copy.players[0].occupations_hand == game.players[0].occupations_hand
