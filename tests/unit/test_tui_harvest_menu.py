"""TUI 收成選單：回家後按 h，逐玩家先問餵食、工坊、繁殖再收成。"""

import asyncio

from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_pasture_at
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.choice_view import ChoiceScreen


def _menu_app():
    """開到第 4 回合（收成回合）且已回家的 app，等著收成。"""
    app = OysterOmeletteApp()
    game = Game.setup(2)
    while game.round < 3:
        game.prepare_round()
        game.return_home(force=True)
    game.prepare_round()  # 第 4 回合：收成回合
    game.return_home(force=True)  # 回家了，還沒收成
    app.game = game
    return app


async def _open_menu(app, pilot) -> None:
    await pilot.press("h")
    await pilot.pause()
    assert isinstance(app.screen, ChoiceScreen)


def test_harvest_menu_feed_keep_grain_begs():
    """餵食選「不把小麥蔬菜動物換成食物」：小麥留著、改拿討飯卡。"""
    app = _menu_app()
    p1 = app.game.players[0]
    p1.food = 0
    p1.grain = 4

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _open_menu(app, pilot)
            await pilot.press("2")  # 不把小麥蔬菜動物換成食物
            await pilot.pause()
            # 玩家 1 沒工坊沒動物，直接輪到玩家 2 的餵食；Esc 用預設。
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("escape")
            await pilot.pause()
            assert p1.grain == 4
            assert p1.begging == 4
            assert app.game.harvested

    asyncio.run(go())


def test_harvest_menu_custom_grain_count():
    """餵食選逐項指定：只用 2 顆小麥，其餘討飯。"""
    app = _menu_app()
    p1 = app.game.players[0]
    p1.food = 0
    p1.grain = 4

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _open_menu(app, pilot)
            labels = [label for label, _picks in app.screen._options]
            custom = next(i for i, label in enumerate(labels) if "逐項指定" in label)
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(custom))
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            grain_labels = [label for label, _picks in app.screen._options]
            two = next(
                i for i, label in enumerate(grain_labels) if "2" in label and "小麥" in label
            )
            await pilot.press(option_number(two))
            await pilot.pause()
            # 沒蔬菜沒動物，輪到玩家 2；Esc 用預設。
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("escape")
            await pilot.pause()
            assert p1.grain == 2
            assert p1.begging == 2
            assert app.game.harvested

    asyncio.run(go())


def test_harvest_menu_skip_joinery():
    """有木工坊時會問要不要換；選不換就留木頭。"""
    app = _menu_app()
    p1 = app.game.players[0]
    p1.majors.append("joinery")
    p1.wood = 1

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _open_menu(app, pilot)
            await pilot.press("1")  # 玩家 1 餵食：自動吃飽
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            assert any("木工坊" in label for label in labels)
            skip_index = next(i for i, label in enumerate(labels) if "木工坊" in label)
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(skip_index))
            await pilot.pause()
            await pilot.press("escape")  # 玩家 2 全用預設
            await pilot.pause()
            assert p1.wood == 1

    asyncio.run(go())


def test_harvest_menu_breed_prefer_boar():
    """羊豬都成年但容量只剩 1 位時，可以指定先讓野豬生。"""
    app = _menu_app()
    p1 = app.game.players[0]
    farm = p1.farm
    # 兩塊 1 格牧場：容量 4，剛好比 2 羊 + 2 豬多一次繁殖位。
    assert enclose_pasture_at(farm, 0, 1) > 0
    assert enclose_pasture_at(farm, 0, 2) > 0
    p1.sheep = 2
    p1.wild_boar = 2

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await _open_menu(app, pilot)
            await pilot.press("1")  # 玩家 1 餵食：自動吃飽
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            assert any("野豬先" in label for label in labels)
            boar_index = next(i for i, label in enumerate(labels) if "野豬先" in label)
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(boar_index))
            await pilot.pause()
            await pilot.press("escape")  # 玩家 2 全用預設
            await pilot.pause()
            assert p1.wild_boar == 3
            assert p1.sheep == 2

    asyncio.run(go())
