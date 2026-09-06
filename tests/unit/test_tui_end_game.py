"""第 14 回合收成後，畫面要停在結算，不能把整個遊戲弄沒。"""

import asyncio

from oyster_omelette.game import Game
from oyster_omelette.harvest import HARVEST_ROUNDS
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.harvest_view import HarvestSummaryScreen
from oyster_omelette.tui.score_view import ScoreScreen


def _round_14_ready_to_go_home() -> OysterOmeletteApp:
    """開到第 14 回合工作階段，工人都放完，按 R 就會回家並收成。"""
    app = OysterOmeletteApp()
    game = Game.setup(2, round_cards=["fences"] * 14)
    for _ in range(13):
        game.prepare_round()
        game.return_home(force=True)
        if game.round in HARVEST_ROUNDS:
            game.harvest()
    game.prepare_round()
    for player in game.players:
        player.unplaced_workers = 0
    app.game = game
    return app


def test_round_14_harvest_opens_score_screen():
    """第 14 回合回家並收成後，要跳出結算畫面，上面有總分。"""
    app = _round_14_ready_to_go_home()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            assert app.game.is_finished()
            assert isinstance(app.screen, HarvestSummaryScreen)
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ScoreScreen)
            title = app.screen.query_one("#score-title").render()
            assert "結算" in str(title)
            table = app.screen.query_one("#score-table").render()
            assert "總分" in str(table)
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ScoreScreen)

    asyncio.run(go())


def test_final_score_l_saves_game_log(tmp_path, monkeypatch):
    """結算畫面按 L 把記錄存成檔，畫面還在。"""
    from oyster_omelette.tui import score_view

    monkeypatch.setattr(score_view, "record_dir", lambda: tmp_path)
    app = _round_14_ready_to_go_home()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            assert isinstance(app.screen, HarvestSummaryScreen)
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ScoreScreen)
            await pilot.press("l")
            await pilot.pause()
            assert isinstance(app.screen, ScoreScreen)
            files = list(tmp_path.glob("oyster-*.txt"))
            assert files, "應寫出紀錄檔"
            text = files[0].read_text(encoding="utf-8")
            assert "總分" in text
            assert "遊戲記錄" in text
            hint = str(app.screen.query_one("#score-hint").render())
            assert "已存" in hint

    asyncio.run(go())
