"""農場 modal 底部要有按鍵提示列（仿選卡 modal 的 #card-hint）。"""

import asyncio

from textual.app import App
from textual.widgets import Static

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.game import Game as _Game
from oyster_omelette.theme import DEFAULT_THEME
from oyster_omelette.tui.farm_view import FarmScreen


class _ModalApp(App):
    def __init__(self, modal) -> None:
        super().__init__()
        self._modal = modal

    def compose(self):
        yield Static("background")

    def on_mount(self) -> None:
        self.push_screen(self._modal)


def _farm_screen(multi: bool = False) -> FarmScreen:
    game = _Game.setup(2, round_cards=list(DEFAULT_ROUND_CARDS))
    return FarmScreen(
        game.players[0],
        DEFAULT_THEME,
        legal={(0, 0)},
        title="選擇農場格",
        multi=multi,
    )


def test_farm_screen_shows_hint_bar():
    modal = _farm_screen()

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)):
            hint = modal.query_one("#farm-hint", Static)
            text = str(hint.render())
            assert "方向鍵" in text
            assert "Enter" in text
            assert "Esc" in text

    asyncio.run(go())


def test_farm_screen_multi_mode_mentions_space_mark():
    """圍籬等多格模式要多說「空白 標記」。"""
    modal = _farm_screen(multi=True)

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)):
            hint = modal.query_one("#farm-hint", Static)
            text = str(hint.render())
            assert "空白" in text
            assert "方向鍵" in text
            assert "Enter" in text
            assert "Esc" in text

    asyncio.run(go())
