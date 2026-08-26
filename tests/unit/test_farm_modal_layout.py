"""農場 modal 要置中，提示列要跟格線一起出現在畫面上。"""

import asyncio

from textual.app import App
from textual.containers import Vertical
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


def _farm_screen() -> FarmScreen:
    game = _Game.setup(2, round_cards=list(DEFAULT_ROUND_CARDS))
    return FarmScreen(
        game.players[0],
        DEFAULT_THEME,
        legal={(0, 0)},
        title="選擇農場格",
    )


def test_farm_modal_is_centered_with_hint_inside_box():
    """格線與提示列要包在同一個置中容器裡。"""
    modal = _farm_screen()

    async def go():
        async with _ModalApp(modal).run_test(size=(120, 35)) as pilot:
            await pilot.pause()
            box = modal.query_one("#farm-box", Vertical)
            grid = modal.query_one("#farm-grid")
            hint = modal.query_one("#farm-hint", Static)
            box_region = box.region
            assert box_region.x == (120 - box_region.width) // 2
            # 提示列跟格線同樣落在容器內（水平一致），不會被丟到畫面左邊。
            assert hint.region.x == grid.region.x
            assert 0 <= hint.region.y < 35

    asyncio.run(go())
