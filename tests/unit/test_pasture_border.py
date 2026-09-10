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
            # 1 格牧場四邊都有籬笆
            assert fenced.has_class("fence-n")
            assert fenced.has_class("fence-s")
            assert fenced.has_class("fence-e")
            assert fenced.has_class("fence-w")
            plain = by_pos[(1, 1)]
            assert not plain.has_class("fence-n")
            assert not plain.has_class("fence-s")
            assert not plain.has_class("fence-e")
            assert not plain.has_class("fence-w")
            # 牧場格內容不再放 pasture emoji
            assert str(DEFAULT_THEME.icon("pasture")) not in str(fenced.render())
            css = FarmCellWidget.DEFAULT_CSS
            assert "border-top" in css
            assert ".fence-n" in css

    asyncio.run(go())


def test_two_cell_pasture_omits_shared_inner_edges():
    """兩格連成一塊時，大圖只畫外圍 6 邊，中間共用邊不要黃框。"""
    from oyster_omelette.pastures import enclose_shape

    game = Game.setup(1)
    player = game.players[0]
    assert enclose_shape(player.farm, {(0, 1), (0, 2)}) == 6

    async def go():
        async with _GridApp().run_test(size=(80, 30)) as pilot:
            await pilot.pause()
            grid = pilot.app.query_one(FarmGrid)
            grid.show_player(player, DEFAULT_THEME)
            await pilot.pause()
            by_pos = {(w.row, w.col): w for w in grid.query(FarmCellWidget)}
            left = by_pos[(0, 1)]
            right = by_pos[(0, 2)]
            for side in ("fence-n", "fence-s", "fence-w"):
                assert left.has_class(side)
            assert not left.has_class("fence-e")
            for side in ("fence-n", "fence-s", "fence-e"):
                assert right.has_class(side)
            assert not right.has_class("fence-w")
            # 共用邊維持一般格線，不要黃籬笆
            assert left.styles.border_right[0] != "dashed"
            assert right.styles.border_left[0] != "dashed"
            assert left.styles.border_top[0] == "dashed"
            assert right.styles.border_top[0] == "dashed"

    asyncio.run(go())
