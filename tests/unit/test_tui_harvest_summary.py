"""TUI：收成後跳出摘要，第 14 回合關掉後才進結算。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.game import Game
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.harvest_view import HarvestSummaryScreen
from oyster_omelette.tui.score_view import ScoreScreen


def _harvest_home_app():
    """第 4 回合工作階段、工人放完，按 R 會回家並收成。"""
    app = OysterOmeletteApp()
    game = Game.setup(2, round_cards=["fences", *DEFAULT_ROUND_CARDS])
    while game.round < 3:
        game.prepare_round()
        game.return_home(force=True)
    game.prepare_round()
    for player in game.players:
        player.unplaced_workers = 0
        player.food = 4
    app.game = game
    return app


def test_go_home_on_harvest_round_opens_summary():
    app = _harvest_home_app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            assert app.game.harvested
            assert isinstance(app.screen, HarvestSummaryScreen)
            body = str(app.screen.query_one("#harvest-summary").render())
            assert "收成" in body
            assert "玩家1" in body
            await pilot.press("enter")
            await pilot.pause()
            assert not isinstance(app.screen, HarvestSummaryScreen)
            assert not isinstance(app.screen, ScoreScreen)

    asyncio.run(go())
