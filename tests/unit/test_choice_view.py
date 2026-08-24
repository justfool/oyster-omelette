"""選項 modal：預覽文字對有卡的選項走卡摘要、對純規則選項走說明。"""

import asyncio

from textual.app import App
from textual.widgets import Static

from oyster_omelette.picks import CardPicks, FieldPicks
from oyster_omelette.theme import DEFAULT_THEME
from oyster_omelette.tui.choice_view import ChoiceScreen, preview_text


class _ModalApp(App):
    def __init__(self, modal) -> None:
        super().__init__()
        self._modal = modal

    def compose(self):
        yield Static("background")

    def on_mount(self) -> None:
        self.push_screen(self._modal)


def test_preview_for_occupation_shows_card_summary():
    text = preview_text("荷蘭風車", CardPicks(occupation="A063"), DEFAULT_THEME)
    assert "A063" in text
    assert "荷蘭風車" in text


def test_preview_for_minor_shows_card_summary():
    text = preview_text("樹籬看守", CardPicks(minor="A088"), DEFAULT_THEME)
    assert "A088" in text


def test_preview_for_major_shows_major_name():
    text = preview_text("火爐", CardPicks(major="fireplace_2"), DEFAULT_THEME)
    assert "火爐" in text
    assert "主要發展" in text


def test_option_number_runs_digits_zero_then_letters():
    from oyster_omelette.tui.choice_view import option_number

    assert option_number(0) == "1"
    assert option_number(8) == "9"
    assert option_number(9) == "0"
    assert option_number(10) == "A"
    assert option_number(35) == "Z"
    assert option_number(36) == " "


def test_choice_list_shows_more_than_nine_options():
    options = [(f"選項{i}", CardPicks()) for i in range(12)]
    screen = ChoiceScreen("測試", options, DEFAULT_THEME, lambda _index: None)
    screen._index = 10
    text = screen._list_text()
    assert "選項0" in text
    assert "選項11" in text
    assert "→A 選項10" in text
    assert "0 選項9" in text


def test_zero_key_confirms_tenth_option():
    chosen = []
    options = [(f"選項{i}", CardPicks()) for i in range(12)]
    modal = ChoiceScreen("測試", options, DEFAULT_THEME, lambda i: chosen.append(i))

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as pilot:
            await pilot.press("0")
            await pilot.pause()

    asyncio.run(go())
    assert chosen == [9]


def test_letter_a_confirms_eleventh_option():
    chosen = []
    options = [(f"選項{i}", CardPicks()) for i in range(12)]
    modal = ChoiceScreen("測試", options, DEFAULT_THEME, lambda i: chosen.append(i))

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as pilot:
            await pilot.press("a")
            await pilot.pause()

    asyncio.run(go())
    assert chosen == [10]


def test_preview_for_sow_plan_shows_plain_hint():
    text = preview_text("只播種", FieldPicks(sow=True, bake=False), DEFAULT_THEME)
    assert "播種" in text
    assert "不烤" in text
