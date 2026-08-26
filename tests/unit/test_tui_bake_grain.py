"""TUI 烤麵包顆數：選了含烤的做法後，要先問烤幾顆小麥再放工人。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.choice_view import ChoiceScreen
from oyster_omelette.tui.farm_view import FarmScreen


def _bake_app(*, grain=2, vegetable=0, fields=((0, 1),)):
    """翻開糧食生產、玩家 1 有壁爐與小麥，可播可烤。"""
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["sow_and_or_bake", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.has_fireplace = True
    player.grain = grain
    player.vegetable = vegetable
    for row, col in fields:
        player.farm.cells[row][col].kind = CellKind.FIELD
    return app


async def _choose_option(app, pilot, key: str) -> None:
    board = app.query_one("#board")
    board.select_space("sow_and_or_bake")
    board.sync_selection()
    await pilot.pause()
    await pilot.press("enter")
    await pilot.pause()
    assert isinstance(app.screen, ChoiceScreen)
    await pilot.press(key)
    await pilot.pause()


def test_sow_and_bake_asks_how_many_to_bake():
    """選「播種且烤麵包」→ 選田選作物後，要出現「烤幾顆」；只烤 1 顆時留 1 小麥。"""
    app = _bake_app(grain=3)

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _choose_option(app, pilot, "1")  # 播種且烤麵包
            assert isinstance(app.screen, FarmScreen)
            await pilot.press("enter")  # 選 (0,1) 空田
            await pilot.pause()
            await pilot.press("enter")  # 播小麥
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            assert any("烤" in label for label in labels)
            # 「只烤 1 顆」：3 小麥播掉 1、烤掉 1，留 1 小麥在手上，得 2 食。
            labels_with_index = {label: i for i, (label, _p) in enumerate(app.screen._options)}
            only_one = next(label for label in labels_with_index if label.startswith("只烤"))
            index = labels_with_index[only_one]
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(index))
            await pilot.pause()
            player = app.game.players[0]
            cell = player.farm.cell(0, 1)
            assert cell.crop == "grain"
            assert player.grain == 1
            assert player.food == 4

    asyncio.run(go())


def test_bake_only_asks_without_farm_screen():
    """選「只烤麵包」不經過農場選格，直接問烤幾顆；選「不烤」就不動小麥。"""
    app = _bake_app(grain=2)

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _choose_option(app, pilot, "3")  # 只烤麵包
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            assert labels[-1] == "不烤"
            await pilot.press("3")  # 不烤（烤光＋只烤1＋不烤）
            await pilot.pause()
            player = app.game.players[0]
            assert player.grain == 2
            assert player.food == 2

    asyncio.run(go())


def test_no_grain_skips_bake_question():
    """手上沒小麥就不問烤幾顆，直接放工人。"""
    app = _bake_app(grain=0, vegetable=1)

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _choose_option(app, pilot, "3")  # 只烤麵包
            await pilot.pause()
            assert app.game.space("sow_and_or_bake").occupant == 0
            assert app.game.players[0].food == 2

    asyncio.run(go())


def test_only_grain_sown_to_field_skips_bake_question():
    """唯一 1 小麥到田後，不該再問烤幾顆（沒有剩小麥可烤）。"""
    app = _bake_app(grain=1)

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _choose_option(app, pilot, "1")  # 播種且烤麵包
            assert isinstance(app.screen, FarmScreen)
            await pilot.press("enter")  # 選 (0,1) 空田
            await pilot.pause()
            await pilot.press("enter")  # 播小麥
            await pilot.pause()
            # 小麥全種掉，不再問烤幾顆，直接放工人。
            assert not isinstance(app.screen, ChoiceScreen)
            player = app.game.players[0]
            assert player.grain == 0
            assert player.farm.cell(0, 1).crop == "grain"
            assert player.food == 2
            assert app.game.space("sow_and_or_bake").occupant == 0

    asyncio.run(go())
