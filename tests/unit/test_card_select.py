"""選卡 modal（master-detail）：左列表、右卡片詳情、快選與確認。"""

import asyncio

from textual.app import App
from textual.widgets import Static

from oyster_omelette.theme import DEFAULT_THEME
from oyster_omelette.tui.card_select_view import CardSelectionModal
from oyster_omelette.tui.card_widget import CardWidget


class _ModalApp(App):
    def __init__(self, modal) -> None:
        super().__init__()
        self._modal = modal

    def compose(self):
        yield Static("background")

    def on_mount(self) -> None:
        self.push_screen(self._modal)


def _modal(on_confirm):
    options = [("陶工", "A063"), ("農夫", "A116")]
    return CardSelectionModal("選職業卡", options, DEFAULT_THEME, on_confirm)


def test_modal_lists_options_and_shows_selected_card_detail():
    chosen = []
    modal = _modal(lambda index: chosen.append(index))

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as _pilot:
            list_widget = modal.query_one("#card-list")
            assert "陶工" in str(list_widget.render())
            assert "農夫" in str(list_widget.render())
            detail = modal.query_one("#card-detail")
            cards = list(detail.query(CardWidget))
            assert cards
            assert cards[0].card_id == "A063"

    asyncio.run(go())


def test_arrow_next_and_confirm_calls_back_with_selected_index():
    chosen = []
    modal = _modal(lambda index: chosen.append(index))

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as _pilot:
            await _pilot.press("down")
            await _pilot.pause()
            assert modal.index == 1
            detail = modal.query_one("#card-detail")
            cards = list(detail.query(CardWidget))
            assert cards[0].card_id == "A116"
            await _pilot.press("enter")
            await _pilot.pause()
            assert chosen == [1]

    asyncio.run(go())


def test_digit_shortcut_selects_and_confirms():
    chosen = []
    modal = _modal(lambda index: chosen.append(index))

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as _pilot:
            await _pilot.press("2")
            await _pilot.pause()
            assert chosen == [1]

    asyncio.run(go())


def test_hand_and_supply_screens_are_read_only_and_show_card_detail():
    from oyster_omelette.game import Game
    from oyster_omelette.tui.hand_view import HandScreen
    from oyster_omelette.tui.supply_view import SupplyScreen

    game = Game.setup(2)
    hand = HandScreen("玩家1 職業手牌", game.players[0].occupations_hand, DEFAULT_THEME)
    supply = SupplyScreen(game, DEFAULT_THEME)
    assert hand._read_only
    assert supply._read_only

    async def go():
        async with _ModalApp(hand).run_test(size=(100, 40)) as _pilot:
            detail = hand.query_one("#card-detail")
            cards = list(detail.query(CardWidget))
            assert cards

    asyncio.run(go())


def test_lang_toggle_switches_detail_between_zh_and_en():
    """L 鍵切換詳情說明語言：預設中文，按一次變英文，再按回中文。"""
    chosen = []
    options = [("夯土", "A016")]
    modal = CardSelectionModal("選卡", options, DEFAULT_THEME, lambda i: chosen.append(i))

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as pilot:
            detail = modal.query_one("#card-detail")
            cards = list(detail.query(CardWidget))
            assert cards[0].lang == "zh"
            assert "磚頭" in str(cards[0].render())
            await pilot.press("l")
            await pilot.pause()
            cards = list(detail.query(CardWidget))
            assert cards[0].lang == "en"
            assert "fences" in str(cards[0].render())
            await pilot.press("l")
            await pilot.pause()
            cards = list(detail.query(CardWidget))
            assert cards[0].lang == "zh"

    asyncio.run(go())


def test_hand_screen_centers_box_on_real_app():
    """子類 modal（HandScreen）的 CSS 要全域套用，卡片框要真的置中。"""
    from oyster_omelette.game import Game
    from oyster_omelette.tui.app import OysterOmeletteApp
    from oyster_omelette.tui.hand_view import HandScreen

    app = OysterOmeletteApp()
    app.game = Game.setup(2)
    app.game.prepare_round()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.press("c")
            await pilot.pause()
            s = app.screen
            assert isinstance(s, HandScreen)
            box = s.query_one("#card-box")
            # 框要在畫面水平／垂直中間附近，而不是貼左上角
            assert abs(box.region.x + box.region.width / 2 - 70) <= 2
            assert abs(box.region.y + box.region.height / 2 - 20) <= 2

    asyncio.run(go())


def _disabled_options():
    return [("陶工", "A063", True), ("木工", "A116", False)]


def test_enter_on_disabled_option_does_not_confirm():
    chosen = []
    modal = CardSelectionModal(
        "測試", _disabled_options(), DEFAULT_THEME, lambda i: chosen.append(i)
    )

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as pilot:
            await pilot.press("down")
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert chosen == []
            assert modal.is_current
            await pilot.press("up")
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()

    asyncio.run(go())
    assert chosen == [0]


def test_shortcut_on_disabled_option_moves_without_confirm():
    chosen = []
    modal = CardSelectionModal(
        "測試", _disabled_options(), DEFAULT_THEME, lambda i: chosen.append(i)
    )

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as pilot:
            await pilot.press("2")
            await pilot.pause()
            assert modal.index == 1
            assert chosen == []

    asyncio.run(go())


def test_disabled_row_is_dimmed_in_list_text():
    modal = CardSelectionModal("測試", _disabled_options(), DEFAULT_THEME, lambda _i: None)
    text = modal._list_text()
    assert "[dim]" in text
    assert "A116" not in text  # 列表只放名稱，不影響


def _grouped_options():
    """主發／次發混列並帶分隔行：10 張主發、2 張次發，模擬主發編 1~0、次發接 A~。"""
    from oyster_omelette.tui.card_select_view import group_header

    options = [group_header("主要發展")]
    options.extend((f"主發{i}", f"maj_{i}", True) for i in range(10))
    options.append(group_header("次要發展"))
    options.extend([("木工", "A116", True), ("陶工", "A063", True)])
    return options


def test_grouped_modal_renders_dividers_and_skips_them_when_navigating():
    """分隔行要畫出來、不是可選項，方向鍵會跨過它。"""
    chosen = []
    modal = CardSelectionModal(
        "測試", _grouped_options(), DEFAULT_THEME, lambda i: chosen.append(i)
    )

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as pilot:
            text = str(modal.query_one("#card-list").render())
            assert "┄" in text or "──" in text
            assert "主要發展" in text
            assert "次要發展" in text
            # 初始游標停在第一張可選卡，不是分隔行。
            assert modal.index == 1
            for _ in range(12):
                await pilot.press("down")
                await pilot.pause()
            assert modal.index == 12  # 跨過主發與次要分隔行，停到木工
            detail = modal.query_one("#card-detail")
            cards = list(detail.query(CardWidget))
            assert cards[0].card_id == "A116"
            await pilot.press("enter")
            await pilot.pause()
            assert chosen == [12]


def test_grouped_modal_numbering_skips_dividers():
    """分隔行不佔編號：主發編 1，次發第一張接 A。"""
    modal = CardSelectionModal("測試", _grouped_options(), DEFAULT_THEME, lambda _i: None)
    lines = modal._list_text().split("\n")
    assert "── 主要發展 ──" in lines[0]
    assert "1 主發0" in lines[1]
    assert "0 主發9" in lines[10]
    assert "── 次要發展 ──" in lines[11]
    assert "A 木工" in lines[12]


def test_grouped_modal_shortcut_picks_second_group_minor():
    """快捷 A 選次要發展第一張，會跳過主發與分隔行。"""
    chosen = []
    modal = CardSelectionModal(
        "測試", _grouped_options(), DEFAULT_THEME, lambda i: chosen.append(i)
    )

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as pilot:
            await pilot.press("a")
            await pilot.pause()
            assert chosen == [12]


def _improvement_style_options():
    """發展技術那種長清單：10 張主發（最後是井）再接次要。"""
    from oyster_omelette.majors import ALL_MAJORS
    from oyster_omelette.theme import MAJOR_NAMES
    from oyster_omelette.tui.card_select_view import group_header

    options = [group_header("主要發展")]
    options.extend((MAJOR_NAMES[major_id], major_id, True) for major_id in ALL_MAJORS)
    options.append(group_header("次要發展"))
    options.extend((f"次要{i}", f"min_{i}", True) for i in range(7))
    return options


def _cursor_row_visible(modal) -> bool:
    wrap = modal.query_one("#card-list-wrap")
    top = int(wrap.scroll_y)
    height = wrap.size.height
    return top <= modal.index < top + height


def test_improvement_list_scrolls_so_cursor_stays_visible_past_well():
    """畫面不夠高時，方向鍵過井之後左邊清單要跟著捲，指標不能消失。"""
    from oyster_omelette.tui.card_select_view import CardListModal

    modal = CardListModal(
        "發展技術",
        _improvement_style_options(),
        DEFAULT_THEME,
        on_confirm=lambda _i: None,
    )

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 24)) as pilot:
            well_index = next(i for i, item in enumerate(modal.items) if item[1] == "well")
            while modal.index <= well_index:
                await pilot.press("down")
                await pilot.pause()
            await pilot.pause()
            assert modal.items[modal.index][1] != "well"
            assert modal.items[modal.index][1] != "__group__"
            assert _cursor_row_visible(modal)

    asyncio.run(go())
