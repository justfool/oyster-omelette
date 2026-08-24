"""TUI 連做入口：農場擴建選格後，可選只蓋這格或連蓋到材料用完。"""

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


def test_expansion_can_keep_building_until_material_runs_out():
    """擴建選一格後問要不要連蓋：連蓋會把 12 木 4 蘆用成兩間新房。"""
    app = _expansion_app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("farm_expansion")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            await pilot.press("enter")  # 選第一個合法格
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            assert any("連蓋" in label for label in labels)
            keep_index = next(i for i, label in enumerate(labels) if "連蓋" in label)
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(keep_index))
            await pilot.pause()
            player = app.game.players[0]
            assert player.farm.room_count() == 4
            assert player.wood == 0
            assert player.reed == 0

    asyncio.run(go())
