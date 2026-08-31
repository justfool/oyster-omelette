"""卡片 widget：border title 與內文分區。"""

from oyster_omelette.theme import DEFAULT_THEME
from oyster_omelette.tui.card_widget import CARD_HEIGHT, CARD_WIDTH, card_body, card_title


def test_a004_cost_shows_food_or_grain():
    body = card_body("A004", DEFAULT_THEME)
    assert "／" in body.split("\n")[0]


def test_occupation_card_title_shows_id_and_name():
    title = card_title("A116", DEFAULT_THEME)
    assert "A116" in title


def test_occupation_card_body_single_line_cost_prereq_reward():
    body = card_body("A063", DEFAULT_THEME)
    lines = body.split("\n")
    # 費／需／打出合成一行；職業不再單列類型行。
    assert "費用" in lines[0]
    assert "需求" in lines[0]
    assert "打出" in lines[0]
    assert "次要發展" not in lines[0]
    assert "職業" not in lines[0]


def test_prereq_translated_to_chinese():
    body = card_body("A038", DEFAULT_THEME)  # 5 Sheep
    assert "5 隻綿羊" in body
    assert "5 Sheep" not in body


def test_major_card_title_is_zh_name():
    title = card_title("fireplace_2", DEFAULT_THEME)
    assert "火爐" in title


def test_major_card_body_shows_cost_effect_and_vp():
    body = card_body("fireplace_2", DEFAULT_THEME)
    # 主要發展格內只放費用、效果、VP；不再放 kind/prereq/打出。
    assert body.startswith("費用")
    assert "烤麵包" in body
    assert "VP" in body
    assert "主要發展" not in body
    assert "需求" not in body
    assert "打出" not in body


def test_major_vp_is_on_tags_line_like_occupation():
    # VP 跟職業／次發一樣放在標籤列（第二行），不是效果下方。
    body = card_body("fireplace_2", DEFAULT_THEME)
    lines = body.split("\n")
    assert "費用" in lines[0]
    assert "VP +1" in lines[1]
    assert lines[1].startswith("VP")


def test_hearth_shows_return_fireplace_alternative_cost():
    body = card_body("hearth_4", DEFAULT_THEME)
    lines = body.split("\n")
    assert "歸還火爐" in lines[0]
    assert "費用 歸還火爐 或" in lines[0]
    assert "升級為壁爐" in body
    assert "VP +1" in lines[1]


def test_well_card_body_lists_five_round_effect():
    body = card_body("well", DEFAULT_THEME)
    assert "5 回合" in body
    assert "VP" in body


def test_workshop_card_body_lists_convert_and_endgame_bonus():
    body = card_body("joinery", DEFAULT_THEME)
    assert "1 木" in body
    assert "終局" in body


def test_size_constants_are_reasonable():
    assert CARD_WIDTH >= 20
    assert CARD_HEIGHT >= 6
