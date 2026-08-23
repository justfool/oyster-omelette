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