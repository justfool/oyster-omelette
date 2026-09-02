"""卡牌說明資料層與詳情渲染。"""

from oyster_omelette.card_text import card_text
from oyster_omelette.card_text_data import CARD_TEXT, CardText
from oyster_omelette.theme import DEFAULT_THEME
from oyster_omelette.tui.card_widget import card_detail_text

UNKNOWN = "ZZ99"  # 不存在的卡號


def test_card_text_zh_and_en_for_sample_card():
    assert card_text("A016", "zh").startswith("當你打出此卡時")
    assert card_text("A016", "en").startswith("When you play this card")


def test_card_text_unknown_card_is_empty():
    assert card_text(UNKNOWN, "zh") == ""
    assert card_text(UNKNOWN, "en") == ""


def test_card_text_en_falls_back_to_zh_for_unknown_lang():
    assert card_text("A016", "fr") == card_text("A016", "zh")


def test_card_text_is_easily_replaceable_dict():
    # 以卡號為鍵的資料檔，可整份抽換：抽換一個 entry 即可。
    CARD_TEXT[UNKNOWN] = CardText(zh="測試中", en="Test")
    try:
        assert card_text(UNKNOWN, "zh") == "測試中"
        assert card_text(UNKNOWN, "en") == "Test"
    finally:
        del CARD_TEXT[UNKNOWN]


def test_detail_text_includes_chinese_text_by_default():
    body = card_detail_text("A016", DEFAULT_THEME)
    assert "說明（中文）" in body
    assert "磚頭" in body


def test_detail_text_switches_to_english():
    body = card_detail_text("A016", DEFAULT_THEME, lang="en")
    assert "說明（EN）" in body
    assert "fences" in body


def test_detail_text_for_card_without_translation_has_no_section():
    body = card_detail_text(UNKNOWN, DEFAULT_THEME)
    assert "說明" not in body


def test_detail_text_for_major_keeps_existing_effect():
    body = card_detail_text("fireplace_2", DEFAULT_THEME)
    assert "烤麵包" in body


def test_artifex_late_cards_have_chinese_text():
    assert card_text("A003", "zh")
    assert card_text("A129", "zh")
    assert "說明（中文）" in card_detail_text("A003", DEFAULT_THEME)
    assert "說明（中文）" in card_detail_text("A162", DEFAULT_THEME)
