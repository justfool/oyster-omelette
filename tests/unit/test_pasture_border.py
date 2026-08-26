"""農場大圖的牧場格：不用 emoji，改用框線顏色標示。"""

import asyncio

from textual.app import App

from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_pasture_at
from oyster_omelette.theme import DEFAULT_THEME
from oyster_omelette.tui.farm_view import FarmCellWidget, FarmGrid


class _GridApp(App):
    def compose(self):
        yield FarmGrid()


def _fenced_player():
    game = Game.setup(1)
    player = game.players[0]
    assert enclose_pasture_at(player.farm, 0, 2) > 0
    return player


def test_pastured_cell_gets_border_class_not_emoji():
    player = _fenced_player()

    async def go():
        async with _GridApp().run_test(size=(80, 30)) as pilot:
            await pilot.pause()
            grid = pilot.app.query_one(FarmGrid)
            grid.show_player(player, DEFAULT_THEME)
            await pilot.pause()
            await pilot.pause()
            by_pos = {(w.row, w.col): w for w in grid.query(FarmCellWidget)}
            fenced = by_pos[(0, 2)]
            assert fenced.has_class("pastured")
            plain = by_pos[(1, 1)]
            assert not plain.has_class("pastured")
            # 牧場格內容不再放 pasture emoji
            assert str(DEFAULT_THEME.icon("pasture")) not in str(fenced.render())
            # 樣式要有一條 .pastured 的框線規則（規則定義在格子 widget 上）
            css_section = FarmCellWidget.DEFAULT_CSS.split(".pastured")[1]
            assert "border" in css_section

    asyncio.run(go())
