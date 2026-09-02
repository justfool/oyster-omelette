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
