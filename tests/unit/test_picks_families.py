"""行動家族 Picks：一格一族，None 欄位跟自動代打。"""

from oyster_omelette.game import Game
from oyster_omelette.picks import (
    CardPicks,
    Picks,
    default_space_picks,
    merge_picks,
    picks_family_error,
)


def test_lessons_default_plan_is_card_picks():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    plan = default_space_picks(player, game.space("lessons"), game)
    assert isinstance(plan, CardPicks)
    assert plan.occupation == player.occupations_hand[0]


def test_meeting_place_default_plan_is_card_picks():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    plan = default_space_picks(player, game.space("meeting_place"), game)
    assert isinstance(plan, CardPicks)
    assert plan.minor is None


def test_card_spaces_reject_other_picks_type():
    game = Game.setup(1)
    game.prepare_round()
    assert picks_family_error("lessons", Picks()) == "wrong_picks"
    assert picks_family_error("major_or_minor", Picks()) == "wrong_picks"


def test_unmigrated_space_still_takes_legacy_picks():
    assert picks_family_error("sow_and_or_bake", Picks()) == ""


def test_place_worker_rejects_legacy_picks_on_lessons():
    game = Game.setup(1)
    game.prepare_round()
    result = game.place_worker(0, "lessons", picks=Picks())
    assert not result.ok
    assert "wrong_picks" in result.error


def test_merge_picks_only_overrides_non_none_fields():
    auto = CardPicks(occupation="A001")
    merged = merge_picks(auto, CardPicks(minor=""))
    assert merged.occupation == "A001"
    assert merged.minor == ""
