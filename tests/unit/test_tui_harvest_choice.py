"""TUI：收成回合 R 只回家；之後每位玩家 R 自動或 H 手動。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.game import Game
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.choice_view import ChoiceScreen
from oyster_omelette.tui.harvest_view import HarvestSummaryScreen


def _round_4_work_done() -> OysterOmeletteApp:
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


def test_r_goes_home_without_harvesting():
    app = _round_4_work_done()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            assert app.game.work_phase is False
            assert app.game.harvested is False
            assert not isinstance(app.screen, HarvestSummaryScreen)
            assert not isinstance(app.screen, ChoiceScreen)
            assert "R 自動" in app.messages[-1] or "手動" in app.messages[-1]

    asyncio.run(go())


def test_each_player_r_then_summary():
    app = _round_4_work_done()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            await pilot.press("r")  # 回家
            await pilot.pause()
            await pilot.press("r")  # 玩家1 自動
            await pilot.pause()
            assert app.game.harvested is False
            await pilot.press("r")  # 玩家2 自動
            await pilot.pause()
            assert app.game.harvested
            assert isinstance(app.screen, HarvestSummaryScreen)

    asyncio.run(go())
