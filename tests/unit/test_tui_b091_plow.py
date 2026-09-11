"""TUI：B091 耕地助手放日工時，先彈農場大圖讓玩家選要犁的田。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.choice_view import ChoiceScreen
from oyster_omelette.tui.farm_view import FarmScreen


def _app() -> OysterOmeletteApp:
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["day_laborer", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    app.game.players[0].occupations_played = ["B091"]
    return app


def test_day_laborer_opens_farm_screen_and_plows_chosen_cell():
    """選日工先出現 FarmScreen，確認後田落在選的那格（第 1 列第 3 格）。"""
    app = _app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            board = app.query_one("#board")
            board.select_space("day_laborer")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            # 游標預設停在第一塊合法空地（0,1），往右一格到（0,2）。
            assert app.screen.grid.cursor == (0, 1)
            await pilot.press("right")
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            player = app.game.players[0]
            assert player.farm.cell(0, 2).kind == CellKind.FIELD
            assert player.farm.cell(0, 1).kind == CellKind.EMPTY
            assert app.game.space("day_laborer").occupant == 0

    asyncio.run(go())


def test_cancel_keeps_worker_home():
    """Esc 取消選格：整個放置取消，工人留在家裡。"""
    app = _app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            board = app.query_one("#board")
            board.select_space("day_laborer")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            await pilot.press("escape")
            await pilot.pause()
            assert app.game.space("day_laborer").occupant is None
            assert app.game.players[0].unplaced_workers == 2
            assert app.game.players[0].farm.field_count() == 0

    asyncio.run(go())


def test_without_card_places_directly():
    """沒打耕地助手就不問選格，直接放工人。"""
    app = _app()
    app.game.players[0].occupations_played = []

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            board = app.query_one("#board")
            board.select_space("day_laborer")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert not isinstance(app.screen, FarmScreen)
            assert app.game.space("day_laborer").occupant == 0
            assert app.game.players[0].farm.field_count() == 0

    asyncio.run(go())


def test_skip_plow_still_takes_day_laborer_food():
    app = _app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            board = app.query_one("#board")
            board.select_space("day_laborer")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("2")
            await pilot.pause()
            player = app.game.players[0]
            assert app.game.space("day_laborer").occupant == 0
            assert player.farm.field_count() == 0
            assert player.food == 4

    asyncio.run(go())
