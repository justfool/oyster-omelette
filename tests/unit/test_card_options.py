"""主發／次發／職業選項建構：列全部、帶 enabled 旗標（費用或前提不符為 False）。"""

from oyster_omelette.game import Game
from oyster_omelette.majors import ALL_MAJORS
from oyster_omelette.theme import DEFAULT_THEME
from oyster_omelette.tui.app import (
    improvement_options,
    minor_options,
    occupation_options,
)


def _ready_game(*round_cards):
    game = Game.setup(1, round_cards=list(round_cards))
    game.prepare_round()
    return game


def test_improvement_options_list_all_supply_majors_with_flags():
    game = _ready_game("major_or_minor")
    player = game.players[0]
    for resource in ("wood", "clay", "reed", "stone"):
        setattr(player, resource, 0)
    options = improvement_options(game, player, DEFAULT_THEME)
    majors = [
        (label, card_id, enabled) for label, card_id, enabled in options if card_id in ALL_MAJORS
    ]
    assert len(majors) == len(ALL_MAJORS)
    assert all(enabled is False for _l, _c, enabled in majors)


def test_improvement_options_mark_affordable_major_enabled():
    game = _ready_game("major_or_minor")
    player = game.players[0]
    player.clay = 5
    options = improvement_options(game, player, DEFAULT_THEME)
    by_card = {card_id: enabled for _label, card_id, enabled in options}
    assert by_card["fireplace_2"] is True
    assert by_card["well"] is False  # 井要 1 木 3 石，身上沒有


def test_improvement_options_include_all_minors_and_renovation_prompt():
    game = _ready_game("renovation")
    player = game.players[0]
    hand = list(player.minors_hand)
    options = improvement_options(game, player, DEFAULT_THEME, space_id="renovation")
    ids = [card_id for _label, card_id, _e in options]
    for card_id in hand:
        assert card_id in ids
    prompts = [(label, enabled) for label, card_id, enabled in options if not card_id]
    assert any("翻修" in label for label, _e in prompts)


def test_improvement_options_group_major_then_minor_with_dividers():
    """發展技術：主要發展與次要發展中間要有分隔行，順序先主後次。"""
    from oyster_omelette.tui.card_select_view import GROUP_HEADER

    game = _ready_game("major_or_minor")
    player = game.players[0]
    options = improvement_options(game, player, DEFAULT_THEME)
    headers = [
        (i, label) for i, (label, card_id, _e) in enumerate(options) if card_id == GROUP_HEADER
    ]
    assert len(headers) == 2
    (major_at, major_label), (minor_at, minor_label) = headers
    assert major_at < minor_at
    assert "主要" in major_label
    assert "次要" in minor_label
    majors_between = [
        card_id for _label, card_id, _e in options[major_at + 1 : minor_at] if card_id in ALL_MAJORS
    ]
    assert len(majors_between) == len(ALL_MAJORS)


def test_improvement_major_label_has_no_emoji_icon():
    """主要發展列在選項清單時不要加 emoji，跟次要發展並列才一致。"""
    from oyster_omelette.theme import MAJOR_NAMES
    from oyster_omelette.tui.goods_view import card_zh

    game = _ready_game("major_or_minor")
    player = game.players[0]
    options = improvement_options(game, player, DEFAULT_THEME)
    for label, card_id, _e in options:
        if card_id in ALL_MAJORS:
            assert label == MAJOR_NAMES[card_id]
    # card_zh 本身對主發也不帶圖示。
    assert card_zh("fireplace_2", DEFAULT_THEME) == MAJOR_NAMES["fireplace_2"]


def test_renovation_option_shows_cost_and_disables_if_unaffordable():
    game = _ready_game("renovation")
    player = game.players[0]
    player.clay = 2
    player.reed = 1
    options = improvement_options(game, player, DEFAULT_THEME, space_id="renovation")
    renovate = next(item for item in options if item[1] == "" and "翻修" in item[0])
    assert "磚頭×2" in renovate[0]
    assert "蘆葦×1" in renovate[0]
    assert renovate[2] is True
    player.clay = 0
    options = improvement_options(game, player, DEFAULT_THEME, space_id="renovation")
    renovate = next(item for item in options if item[1] == "" and "翻修" in item[0])
    assert renovate[2] is False


def test_renovation_grays_major_that_cannot_be_paid_after_renovate():
    """身上 2 磚剛好夠翻修，翻修後就付不起火爐，選單要灰階。"""
    game = _ready_game("renovation")
    player = game.players[0]
    player.clay = 2
    player.reed = 1
    options = improvement_options(game, player, DEFAULT_THEME, space_id="renovation")
    by_card = {card_id: enabled for _label, card_id, enabled in options}
    assert by_card["fireplace_2"] is False
    player.clay = 4
    options = improvement_options(game, player, DEFAULT_THEME, space_id="renovation")
    by_card = {card_id: enabled for _label, card_id, enabled in options}
    assert by_card["fireplace_2"] is True


def test_renovation_keeps_hearth_enabled_when_fireplace_can_be_returned():
    """翻修會把磚用完，但已有火爐時壁爐仍可選：歸還火爐免費換。"""
    game = _ready_game("renovation")
    player = game.players[0]
    player.majors = ["fireplace_2"]
    player.has_fireplace = True
    game.major_supply.remove("fireplace_2")
    player.clay = 2
    player.reed = 1
    options = improvement_options(game, player, DEFAULT_THEME, space_id="renovation")
    by_card = {card_id: enabled for _label, card_id, enabled in options}
    assert by_card["hearth_4"] is True
    assert by_card["hearth_5"] is True
    assert by_card["fireplace_3"] is False
    labels = {card_id: label for label, card_id, _e in options}
    assert "歸還火爐" in labels["hearth_4"]
    assert "歸還火爐" in labels["hearth_5"]


def test_minor_options_keep_skip_prompt_and_all_hand():
    game = _ready_game("meeting_place")
    player = game.players[0]
    hand = list(player.minors_hand)
    options = minor_options(game, player, DEFAULT_THEME)
    assert options[0][2] is True  # 不打次要發展一定可選
    ids = [card_id for _label, card_id, _e in options]
    assert all(card_id in ids for card_id in hand)


def test_occupation_options_flag_by_food_cost():
    game = _ready_game("lessons")
    player = game.players[0]
    player.food = 0
    hand = list(player.occupations_hand)
    options = occupation_options(game, player, "lessons", DEFAULT_THEME)
    assert len(options) == len(hand)
    assert all(enabled for _l, _c, enabled in options)  # 第一張免費
    player.occupations_played.append(hand[0])
    options = occupation_options(game, player, "lessons", DEFAULT_THEME)
    assert all(not enabled for _l, _c, enabled in options)
