"""TUI 圍籬多格選取：空白鍵標記多格、Enter 確認圍成一塊任意形狀。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.game import Game
from oyster_omelette.pastures import pasture_cells
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.farm_view import FarmScreen


def _fence_app():
    """翻開圍籬回合卡、玩家 1 木頭足夠。"""
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["fences", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    app.game.players[0].wood = 20
    return app


async def _open_fence_screen(app, pilot):
    board = app.query_one("#board")
    board.select_space("fences")
    board.sync_selection()
    await pilot.pause()
    await pilot.press("enter")
    await pilot.pause()
    assert isinstance(app.screen, FarmScreen)


def test_multi_cell_fence_marks_and_confirms():
    """標記兩個相鄰格後確認：兩格都圍進同一塊牧場，木頭照段數扣。"""
    app = _fence_app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _open_fence_screen(app, pilot)
            # 游標停在第一個合法格（房間旁邊的空地）。
            await pilot.press("space")  # 標記第一格
            await pilot.press("right")
            await pilot.press("space")  # 標記右邊那格
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            player = app.game.players[0]
            fenced = pasture_cells(player.farm)
            assert (0, 1) in fenced
            assert (0, 2) in fenced
            # 2 格相鄰：外圍北南各 2 段、東西各 1 段 = 6 段。
            assert player.farm.fences.used() == 6
            assert player.wood == 14
            assert app.game.space("fences").occupant == 0

    asyncio.run(go())


def test_multi_cell_without_marks_uses_cursor():
    """沒有標記任何格時，Enter 就只確認游標那一格（原行為）。"""
    app = _fence_app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _open_fence_screen(app, pilot)
            await pilot.press("enter")
            await pilot.pause()
            player = app.game.players[0]
            fenced = pasture_cells(player.farm)
            assert len(fenced) == 1

    asyncio.run(go())
