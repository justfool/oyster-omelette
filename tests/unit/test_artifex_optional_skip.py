"""Artifex 卡文「可以」可用 skip_cards 跳過。"""

from oyster_omelette.card_effects import A024_after_space
from oyster_omelette.cards import play_minor
from oyster_omelette.effects import OPTIONAL_PROMPTS, optional_cards_on_space, optional_on_harvest
from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game
from oyster_omelette.picks import CardPicks, ExpandPicks


def test_a015_skip_does_not_build_stable():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A015"]
    game.space("forest").accumulated = 7
    game.skip_cards.add("A015")
    assert game.place_worker(0, "forest").ok
    assert player.wood == 7
    assert not any(player.farm.cell(r, c).stable for r in range(3) for c in range(5))


def test_a013_skip_still_gives_clay_but_no_renovate():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.wood = 4
    player.clay = 0
    player.minors_hand.append("A013")
    game.skip_cards.add("A013")
    play_minor(player, "A013", game)
    assert player.clay == 3
    assert player.farm.house_material() == CellKind.WOOD_ROOM


def test_a152_skip_does_not_play_occupation():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A152"]
    player.occupations_hand = ["A117"]
    player.food = 3
    game.skip_cards.add("A152")
    game.return_home(force=True)
    assert "A117" not in player.occupations_played
    assert player.food == 3


def test_a129_skip_does_not_chain_grain_seeds():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A129"]
    player.wood = 5
    player.reed = 2
    game.skip_cards.add("A129")
    assert game.place_worker(
        0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=False, continue_expand=False)
    ).ok
    assert player.grain == 0
    assert player.farm.room_count() >= 3


def test_optional_prompts_cover_bake_renovate_harvest_plow_lessons():
    for card_id in ("A030", "A037", "A076", "A118", "A024", "A168"):
        assert card_id in OPTIONAL_PROMPTS


def test_a030_is_optional_on_bake_spaces_only_with_grain():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A030"]
    player.grain = 0
    bake_spaces = (
        "sow_and_or_bake",
        "major_or_minor",
        "renovation",
        "farmland",
        "plow_and_or_sow",
        "western_quarry",
        "eastern_quarry",
    )
    for space_id in bake_spaces:
        assert "A030" not in optional_cards_on_space(player, space_id, game)
    player.grain = 1
    for space_id in bake_spaces:
        assert "A030" in optional_cards_on_space(player, space_id, game)


def test_a024_is_optional_on_plow_spaces():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A024"]
    assert "A024" in optional_cards_on_space(player, "farmland", game)
    assert "A024" in optional_cards_on_space(player, "plow_and_or_sow", game)


def test_a037_is_optional_on_renovate_spaces():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A037"]
    assert "A037" in optional_cards_on_space(player, "renovation", game)
    assert "A037" in optional_cards_on_space(player, "renovation_and_fences", game)


def test_a168_is_optional_on_lessons_spaces():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A168"]
    for space_id in ("lessons", "lessons_3p", "lessons_4p"):
        assert "A168" in optional_cards_on_space(player, space_id, game)


def test_a118_is_optional_on_harvest():
    game = Game.setup(1)
    game.prepare_round()
    game.players[0].occupations_played = ["A118"]
    assert "A118" in optional_on_harvest(game)


def test_a076_is_optional_on_round_start_when_clay_and_grain():
    from oyster_omelette.effects import optional_on_round_start

    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A076"]
    player.clay = 1
    player.grain = 0
    assert "A076" not in optional_on_round_start(game)
    player.grain = 1
    assert "A076" in optional_on_round_start(game)


def test_optional_on_round_start_keeps_a090_in_stone_house():
    from oyster_omelette.effects import optional_on_round_start

    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A090"]
    player.food = 1
    for row in player.farm.cells:
        for cell in row:
            if cell.kind == CellKind.WOOD_ROOM:
                cell.kind = CellKind.STONE_ROOM
    assert "A090" in optional_on_round_start(game)


def test_a024_skip_does_not_bake_after_farmland():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A024"]
    player.has_fireplace = True
    player.majors.append("fireplace_2")
    player.grain = 1
    player.food = 0
    game.skip_cards.add("A024")
    assert game.place_worker(0, "farmland").ok
    assert player.grain == 1
    assert player.food == 0


def test_a024_after_space_respects_skip():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.has_fireplace = True
    player.majors.append("fireplace_2")
    player.grain = 1
    player.food = 0
    game.skip_cards.add("A024")
    A024_after_space(game, player, "farmland")
    assert player.grain == 1
    assert player.food == 0


def test_a037_skip_does_not_pay_wood_on_renovate():
    game = Game.setup(1, round_cards=["renovation"] + ["fences"] * 13)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A037"]
    player.minors_hand = []
    player.wood = 3
    player.clay = 2
    player.reed = 1
    player.grain = 0
    game.skip_cards.add("A037")
    assert game.place_worker(0, "renovation", picks=CardPicks(major="", minor="")).ok
    assert player.wood == 3
    assert player.grain == 0


def test_a118_skip_still_grants_free_wood():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A118"]
    player.food = 6
    player.wood = 0
    game.skip_cards.add("A118")
    game.harvest()
    assert player.wood == 1
    assert player.food == 2
