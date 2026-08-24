"""行動家族 Picks：一格一族，None 欄位跟自動代打。"""

from oyster_omelette.game import Game
from oyster_omelette.picks import (
    CardPicks,
    CookPicks,
    ExpandPicks,
    FencePicks,
    FieldPicks,
    MarketPicks,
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
    assert picks_family_error("lessons", FieldPicks()) == "wrong_picks"
    assert picks_family_error("major_or_minor", FieldPicks()) == "wrong_picks"


def test_expand_space_default_plan_is_expand_picks():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    plan = default_space_picks(player, game.space("farm_expansion"), game)
    assert isinstance(plan, ExpandPicks)
    assert plan.continue_expand is True
    with_target = default_space_picks(player, game.space("farm_expansion"), game, target=(0, 1))
    assert isinstance(with_target, ExpandPicks)
    assert with_target.continue_expand is False


def test_expand_space_rejects_other_picks_type():
    assert picks_family_error("farm_expansion", CardPicks()) == "wrong_picks"
    assert picks_family_error("farm_expansion", FieldPicks()) == "wrong_picks"


def test_market_space_default_plan_is_market_picks():
    game = Game.setup(3)
    game.prepare_round()
    player = game.players[0]
    plan = default_space_picks(player, game.space("resource_market_3p"), game)
    assert isinstance(plan, MarketPicks)
    assert plan.market == "reed"


def test_market_space_rejects_other_picks_type():
    assert picks_family_error("resource_market_3p", CardPicks()) == "wrong_picks"
    assert picks_family_error("resource_market_3p", FieldPicks()) == "wrong_picks"


def test_cook_animals_default_plan_is_cook_picks():
    game = Game.setup(1, round_cards=["sheep"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    plan = default_space_picks(player, game.space("sheep"), game)
    assert isinstance(plan, CookPicks)
    assert plan.cook_animals is None


def test_cook_animals_rejects_other_picks_type():
    assert picks_family_error("sheep", CardPicks()) == "wrong_picks"
    assert picks_family_error("cattle", FieldPicks()) == "wrong_picks"


def test_fence_spaces_default_plan_is_fence_picks():
    game = Game.setup(1, round_cards=["fences", "renovation_and_fences"] + ["sheep"] * 12)
    game.prepare_round()
    game.prepare_round()
    player = game.players[0]
    fences = default_space_picks(player, game.space("fences"), game)
    assert isinstance(fences, FencePicks)
    assert fences.continue_fence is True
    renovate = default_space_picks(player, game.space("renovation_and_fences"), game)
    assert isinstance(renovate, FencePicks)
    assert renovate.fence_after_renovate is True


def test_fence_spaces_reject_other_picks_type():
    assert picks_family_error("fences", CardPicks()) == "wrong_picks"
    assert picks_family_error("renovation_and_fences", FieldPicks()) == "wrong_picks"


def test_field_spaces_default_plan_is_field_picks():
    game = Game.setup(1, round_cards=["sow_and_or_bake", "plow_and_or_sow"] + ["fences"] * 12)
    game.prepare_round()
    game.prepare_round()
    player = game.players[0]
    sow_bake = default_space_picks(player, game.space("sow_and_or_bake"), game)
    assert isinstance(sow_bake, FieldPicks)
    assert sow_bake.sow is True
    assert sow_bake.bake is True
    plow_sow = default_space_picks(player, game.space("plow_and_or_sow"), game)
    assert isinstance(plow_sow, FieldPicks)
    assert plow_sow.plow is True
    assert plow_sow.sow is True


def test_field_spaces_reject_other_picks_type():
    assert picks_family_error("sow_and_or_bake", CardPicks()) == "wrong_picks"
    assert picks_family_error("plow_and_or_sow", FencePicks()) == "wrong_picks"


def test_place_worker_rejects_wrong_family_on_lessons():
    game = Game.setup(1)
    game.prepare_round()
    result = game.place_worker(0, "lessons", picks=FieldPicks())
    assert not result.ok
    assert "wrong_picks" in result.error


def test_merge_picks_only_overrides_non_none_fields():
    auto = CardPicks(occupation="A001")
    merged = merge_picks(auto, CardPicks(minor=""))
    assert merged.occupation == "A001"
    assert merged.minor == ""
