"""A010 明示方案與自動代打必須一致：驗證要看這一次的行動格。"""

from oyster_omelette.cards import can_play_minor
from oyster_omelette.effects import extra_family_rooms
from oyster_omelette.game import Game
from oyster_omelette.picks import CardPicks, picks_error


def _ready():
    game = Game.setup(1, round_cards=["major_or_minor"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.minors_hand = ["A010"]
    player.wood, player.reed = 2, 1
    game.major_supply = []
    return game, player


def test_explicit_picks_play_a010_from_major_or_minor():
    game, player = _ready()
    result = game.place_worker(0, "major_or_minor", picks=CardPicks(major="", minor="A010"))
    assert result.ok, result.error
    assert "A010" in player.minors_played
    assert player.wood == 0
    assert player.reed == 0
    assert extra_family_rooms(player) == 1
    assert player.cannot_renovate


def test_auto_without_picks_still_plays_a010():
    game, player = _ready()
    result = game.place_worker(0, "major_or_minor")
    assert result.ok, result.error
    assert "A010" in player.minors_played
    assert player.wood == 0
    assert player.reed == 0


def test_meeting_place_rejects_explicit_a010_and_changes_nothing():
    game, player = _ready()
    result = game.place_worker(0, "meeting_place", picks=CardPicks(major="", minor="A010"))
    assert not result.ok
    assert result.error == "cannot_play_minor"
    assert player.unplaced_workers == 2
    assert game.space("meeting_place").occupant is None
    assert player.wood == 2
    assert player.reed == 1
    assert player.minors_hand == ["A010"]
    assert "A010" not in player.minors_played


def test_validation_uses_this_space_id_not_stale_state():
    """還沒寫 acting_space_id 時，驗證就要看這次要用的格子。"""
    game, player = _ready()
    assert getattr(game, "acting_space_id", "") == ""
    assert can_play_minor(player, "A010", game, space_id="major_or_minor")
    assert not can_play_minor(player, "A010", game, space_id="meeting_place")
    assert picks_error(player, game.space("major_or_minor"), CardPicks(minor="A010"), game) == ""
    assert (
        picks_error(player, game.space("meeting_place"), CardPicks(minor="A010"), game)
        == "cannot_play_minor"
    )
