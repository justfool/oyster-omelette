"""TUI 擴建入口：先問要蓋房還是馬廄，再依方案進入農場大圖。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.game import Game
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.choice_view import ChoiceScreen
from oyster_omelette.tui.farm_view import FarmScreen


def _expansion_app():
    """翻開農場擴建；玩家 1 材料夠蓋兩間房。"""
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["farm_expansion", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.wood = 12
    player.reed = 4
    return app


def test_expansion_asks_what_to_build_then_keeps_building_rooms():
    """選「連蓋房到材料用完」：兩間新房，剩材不會被自動補的馬廄吃掉。"""
    app = _expansion_app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("farm_expansion")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            keep_index = next(i for i, label in enumerate(labels) if "連蓋" in label)
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(keep_index))
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            await pilot.press("enter")  # 選第一個合法格當第一間房
            await pilot.pause()
            player = app.game.players[0]
            assert player.farm.room_count() == 4
            assert player.wood == 2
            assert player.reed == 0
            stables = [
                (r, c)
                for r, row_cells in enumerate(player.farm.cells)
                for c, cell in enumerate(row_cells)
                if cell.stable
            ]
            assert stables == []

    asyncio.run(go())


def test_expansion_can_mark_two_room_cells():
    """選「標記多間房」：空白鍵兩格就只蓋那兩間，材料夠也不連蓋。"""
    app = _expansion_app()
    app.game.players[0].wood = 15
    app.game.players[0].reed = 6

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("farm_expansion")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            mark_index = next(i for i, label in enumerate(labels) if "標記多間房" in label)
            from oyster_omelette.farmyard import ROOM_KINDS, CellKind
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(mark_index))
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            assert app.screen.multi
            await pilot.press("space")
            await pilot.press("left")
            await pilot.press("down")
            await pilot.press("down")
            await pilot.press("space")
            await pilot.press("enter")
            await pilot.pause()
            player = app.game.players[0]
            assert player.farm.room_count() == 4
            assert player.farm.cell(0, 1).kind in ROOM_KINDS
            assert player.farm.cell(2, 0).kind in ROOM_KINDS
            assert player.farm.cell(0, 2).kind == CellKind.EMPTY
            assert player.wood == 5
            assert player.reed == 2

    asyncio.run(go())
