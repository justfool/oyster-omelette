"""TUI 拿動物住不下：羊市放工人前先問住不下的要煮幾隻。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_pasture_at
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.choice_view import ChoiceScreen


def _cook_app():
    """翻開羊市；玩家 1 有壁爐、1 羊與 1 格牧場（容量 3：房 1 + 牧場 2）。羊市堆 4 隻。"""
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["sheep", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.has_fireplace = True
    player.sheep = 1
    assert enclose_pasture_at(player.farm, 0, 1) > 0
    app.game.space("sheep").accumulated = 4
    return app


async def _press_sheep(app, pilot) -> None:
    board = app.query_one("#board")
    board.select_space("sheep")
    board.sync_selection()
    await pilot.pause()
    await pilot.press("enter")
    await pilot.pause()


def test_overflow_opens_cook_question():
    """住不下的動物會先彈「煮幾隻」，選都不煮就全跑、食物不變。"""
    app = _cook_app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _press_sheep(app, pilot)
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            assert any("都不煮" in label for label in labels)
            none_index = next(i for i, label in enumerate(labels) if "都不煮" in label)
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(none_index))
            await pilot.pause()
            player = app.game.players[0]
            # 住下 2 隻（1+1），住不下的 2 隻全跑。
            assert player.sheep == 3
            assert player.food == 2

    asyncio.run(go())


def test_two_pastures_ask_where_to_keep_sheep():
    """兩塊牧場拿羊時會先問關哪一格；選第二塊就把羊放那裡。"""
    from oyster_omelette.pastures import enclose_one_pasture, find_pastures
    from oyster_omelette.tui.farm_view import FarmScreen

    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["sheep", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    enclose_one_pasture(player.farm)
    enclose_one_pasture(player.farm)
    groups = find_pastures(player.farm)
    assert len(groups) == 2

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _press_sheep(app, pilot)
            assert isinstance(app.screen, FarmScreen)
            await pilot.press("enter")
            await pilot.pause()
            assert player.sheep == 1
            assert any(player.farm.cell(*cell).animal == "sheep" for cell in groups[0] | groups[1])

    asyncio.run(go())


def test_cook_one_of_overflow():
    """選只煮 1 隻：壁爐煮羊 1 隻得 2 食，其餘跑掉。"""
    app = _cook_app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _press_sheep(app, pilot)
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            one_index = next(i for i, label in enumerate(labels) if label.startswith("只煮"))
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(one_index))
            await pilot.pause()
            player = app.game.players[0]
            assert player.sheep == 3
            assert player.food == 4

    asyncio.run(go())
