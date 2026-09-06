"""打出游耕時要先選犁哪一格，不能直接代打第一塊空地。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.card_select_view import CardSelectionModal
from oyster_omelette.tui.farm_view import FarmScreen


def test_playing_shifting_cultivation_opens_farm_to_pick_field():
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["meeting_place", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.minors_hand = ["A002"]

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("meeting_place")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            index = next(i for i, (_l, card_id, _e) in enumerate(items) if card_id == "A002")
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(index))
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            assert (0, 2) in app.screen.legal
            app.screen.grid.cursor = (0, 2)
            await pilot.press("enter")
            await pilot.pause()
            assert player.farm.cell(0, 2).kind == CellKind.FIELD
            assert player.farm.cell(0, 1).kind != CellKind.FIELD

    asyncio.run(go())


def test_playing_double_plow_opens_farm():
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["meeting_place", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.minors_hand = ["A020"]
    player.grain = 1

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("meeting_place")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            index = next(i for i, (_l, card_id, _e) in enumerate(items) if card_id == "A020")
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(index))
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)

    asyncio.run(go())
