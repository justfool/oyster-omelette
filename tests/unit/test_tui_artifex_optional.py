"""TUI：Artifex「可以」會問要不要跳過。"""

import asyncio

from oyster_omelette.game import Game
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.choice_view import ChoiceScreen


def test_a015_asks_before_building_stable_and_can_skip():
    app = OysterOmeletteApp()
    app.game = Game.setup(1)
    app.game.prepare_round()
    player = app.game.players[0]
    player.minors_played = ["A015"]
    app.game.space("forest").accumulated = 7

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("forest")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _v in app.screen._options]
            assert any("跳過" in label for label in labels)
            await pilot.press("2")
            await pilot.pause()
            assert player.wood == 7
            assert not any(player.farm.cell(r, c).stable for r in range(3) for c in range(5))

    asyncio.run(go())


def test_a030_asks_after_bake_and_can_skip():
    from oyster_omelette.board import DEFAULT_ROUND_CARDS
    from oyster_omelette.tui.shortcuts import option_number

    app = OysterOmeletteApp()
    app.game = Game.setup(1, round_cards=["sow_and_or_bake", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.minors_played = ["A030"]
    player.majors = ["clay_oven"]
    player.grain = 2
    player.food = 0

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("sow_and_or_bake")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("3")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _v in app.screen._options]
            skip = next(i for i, label in enumerate(labels) if "跳過" in label)
            await pilot.press(option_number(skip))
            await pilot.pause()
            assert player.grain == 1
            assert player.food == 5

    asyncio.run(go())


def test_a076_asks_at_round_start_and_can_skip():
    app = OysterOmeletteApp()
    app.game = Game.setup(1)
    app.game.prepare_round()
    player = app.game.players[0]
    player.minors_played = ["A076"]
    player.clay = 1
    player.grain = 1
    app.game.return_home(force=True)

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            await pilot.press("p")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _v in app.screen._options]
            assert any("跳過" in label for label in labels)
            await pilot.press("2")
            await pilot.pause()
            assert player.clay == 1
            assert player.grain == 1

    asyncio.run(go())


def test_a168_asks_which_animal_and_can_buy_boar():
    from oyster_omelette.pastures import enclose_one_pasture

    app = OysterOmeletteApp()
    app.game = Game.setup(1)
    app.game.prepare_round()
    player = app.game.players[0]
    player.occupations_played = ["A168"]
    player.food = 2
    player.wild_boar = 0
    enclose_one_pasture(player.farm)

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("lessons")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _v in app.screen._options]
            assert any("野豬" in label for label in labels)
            await pilot.press("2")
            await pilot.pause()
            assert player.wild_boar == 1
            assert player.food == 0

    asyncio.run(go())


def test_u_uses_b104_to_exchange_sheep_for_stone():
    app = OysterOmeletteApp()
    app.game = Game.setup(1)
    app.game.prepare_round()
    player = app.game.players[0]
    player.occupations_played = ["B104"]
    player.sheep = 1
    player.stone = 0

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            await pilot.press("u")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("3")
            await pilot.pause()
            assert player.sheep == 0
            assert player.stone == 1

    asyncio.run(go())
