"""TUI 播種選格紅燈測試：糧食生產／耕作選「要播種」後，先在農場選一格田，再選作物。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game as _Game
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.choice_view import ChoiceScreen
from oyster_omelette.tui.farm_view import FarmScreen


def _sow_app(*, grain=0, vegetable=0, fields=(), crops=()):
    """開一個糧食生產格可用的 app：已翻開 sow_and_or_bake 且輪到玩家 1。

    fields 是空田格；crops 是 (列, 行, crop) 已種下的田。
    """
    app = OysterOmeletteApp()
    app.game = _Game.setup(2, round_cards=["sow_and_or_bake", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.grain = grain
    player.vegetable = vegetable
    for row, col in fields:
        player.farm.cells[row][col].kind = CellKind.FIELD
    for row, col, crop in crops:
        cell = player.farm.cells[row][col]
        cell.crop = crop
        cell.crop_count = 3 if crop == "grain" else 2
    return app


async def _choose_sow_pick(app, pilot):
    """在糧食生產格按 Enter 打開選項，再按「2」選「只播種」。"""
    board = app.query_one("#board")
    board.select_space("sow_and_or_bake")
    board.sync_selection()
    await pilot.pause()
    await pilot.press("enter")
    await pilot.pause()
    assert isinstance(app.screen, ChoiceScreen)
    await pilot.press("2")
    await pilot.pause()
    assert isinstance(app.screen, FarmScreen)


def test_pick_sow_opens_farm_selection_not_auto_seed():
    """選「只播種」後要出現農場選格介面，而不是直接自動播滿。"""
    app = _sow_app(grain=1, fields=((0, 1),))

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _choose_sow_pick(app, pilot)
            assert isinstance(app.screen, FarmScreen)

    asyncio.run(go())


def test_pick_sow_grain_on_cell():
    """選一格指定播小麥：該格變 3 小麥，手頭小麥扣 1。"""
    app = _sow_app(grain=1, fields=((0, 1),))

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _choose_sow_pick(app, pilot)
            await pilot.press("enter")  # 選 (0,1) 空田
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("enter")  # 選作物（播小麥）
            await pilot.pause()
            cell = app.game.players[0].farm.cell(0, 1)
            assert cell.crop == "grain"
            assert cell.crop_count == 3
            assert app.game.players[0].grain == 0

    asyncio.run(go())


def test_pick_sow_vegetable_on_cell():
    """選一格指定播蔬菜後，該格變 2 蔬菜、手頭蔬菜扣 1。"""
    app = _sow_app(vegetable=1, fields=((0, 1),))

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _choose_sow_pick(app, pilot)
            await pilot.press("enter")  # 選 (0,1) 空田
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("enter")  # 選作物（播蔬菜）
            await pilot.pause()
            cell = app.game.players[0].farm.cell(0, 1)
            assert cell.crop == "vegetable"
            assert cell.crop_count == 2
            assert app.game.players[0].vegetable == 0

    asyncio.run(go())


def test_pick_sow_only_one_cell_other_stays_empty():
    """種子只夠一格時，播完不再問，另一格保持空。"""
    app = _sow_app(grain=1, fields=((0, 1), (0, 2)))

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _choose_sow_pick(app, pilot)
            # 游標停在第一格合法空田 (0,1)
            assert app.screen.grid.cursor == (0, 1)
            await pilot.press("enter")
            await pilot.pause()
            await pilot.press("enter")  # 播小麥
            await pilot.pause()
            planted = app.game.players[0].farm.cell(0, 1)
            other = app.game.players[0].farm.cell(0, 2)
            assert planted.crop == "grain"
            assert planted.crop_count == 3
            assert other.kind == CellKind.FIELD
            assert other.crop_count == 0
            assert app.game.players[0].grain == 0

    asyncio.run(go())


def test_pick_sow_asks_again_when_empty_fields_and_seeds_remain():
    """兩塊空田、兩顆小麥：播完第一塊還要再選第二塊要種什麼。"""
    app = _sow_app(grain=2, fields=((0, 1), (0, 2)))

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _choose_sow_pick(app, pilot)
            await pilot.press("enter")
            await pilot.pause()
            await pilot.press("enter")  # 第一塊播小麥
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            legal = app.screen.legal
            assert (0, 1) not in legal
            assert (0, 2) in legal
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("enter")  # 第二塊播小麥
            await pilot.pause()
            first = app.game.players[0].farm.cell(0, 1)
            second = app.game.players[0].farm.cell(0, 2)
            assert first.crop == "grain" and first.crop_count == 3
            assert second.crop == "grain" and second.crop_count == 3
            assert app.game.players[0].grain == 0

    asyncio.run(go())


def test_plow_and_sow_farm_allows_the_cell_being_plowed():
    """耕作選耕且播後，要播的田清單包含這回合剛選來犁的空地。"""
    app = OysterOmeletteApp()
    app.game = _Game.setup(2, round_cards=["plow_and_or_sow", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    app.game.players[0].grain = 1

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("plow_and_or_sow")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            await pilot.press("right")
            await pilot.pause()
            plowed = app.screen.grid.cursor
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("enter")  # 耕且播
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            assert plowed in app.screen.legal

    asyncio.run(go())


def test_planted_field_not_selectable():
    """已有作物（非空田）的格不可選，只有空田是合法格。"""
    app = _sow_app(grain=1, fields=((0, 1),), crops=((0, 2, "grain"),))

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _choose_sow_pick(app, pilot)
            legal = app.screen.legal
            assert (0, 1) in legal
            assert (0, 2) not in legal

    asyncio.run(go())
