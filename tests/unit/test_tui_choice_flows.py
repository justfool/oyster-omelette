"""TUI 選擇入口：資源市場可拿石頭、兩張灶都在時可指定換哪張。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.game import Game
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.card_select_view import CardSelectionModal
from oyster_omelette.tui.choice_view import ChoiceScreen


def _market_app():
    """3 人局、已準備第 1 回合，行動板有資源市場。"""
    app = OysterOmeletteApp()
    app.game = Game.setup(3, round_cards=[*DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    return app


def test_market_offers_stone_and_takes_it():
    """建材市場選項要列石頭；選石頭拿 1 石與 1 食。"""
    app = _market_app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("resource_market_3p")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            assert "蘆葦與食物" in labels
            assert "石頭與食物" in labels
            await pilot.press("2")
            await pilot.pause()
            player = app.game.players[0]
            assert player.stone == 1
            assert player.food == 3

    asyncio.run(go())


def _hearth_app():
    """玩家 1 已有壁爐，供應裡兩張灶都在，回合卡先翻改良格。"""
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["major_or_minor", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.majors = ["fireplace_2"]
    player.has_fireplace = True
    return app


def test_hearth_upgrade_can_pick_hearth_5():
    """兩張灶都在時，可以指定免費換成 5 黏土灶，壁爐牌退回且不付黏土。"""
    app = _hearth_app()

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("major_or_minor")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            index = next(
                i for i, (_l, card_id, enabled) in enumerate(items) if card_id == "hearth_5"
            )
            assert enabled_of(items, "hearth_5"), "升級應免費可選"
            # 主發前面有「主要發展」分隔行，快捷鍵用可選序號而非 item 索引。
            key = option_key(index - 1)
            player = app.game.players[0]
            player.clay = 2
            await pilot.press(key)
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            assert any("歸還火爐" in label for label in labels)
            await pilot.press("enter")
            await pilot.pause()
            assert "hearth_5" in player.majors
            assert not any(card.startswith("fireplace") for card in player.majors)
            assert player.clay == 2

    asyncio.run(go())


def test_building_clay_oven_asks_how_many_to_bake():
    """蓋黏土爐且手上有小麥時要問烤幾顆；選不烤就留小麥。"""
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["major_or_minor", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.clay = 3
    player.stone = 1
    player.grain = 2
    player.food = 2

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("major_or_minor")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            index = next(
                i for i, (_l, card_id, enabled) in enumerate(items) if card_id == "clay_oven"
            )
            key = option_key(index - 1)
            await pilot.press(key)
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            assert any("烤" in label for label in labels)
            skip = next(i for i, label in enumerate(labels) if "不烤" in label)
            await pilot.press(option_key(skip))
            await pilot.pause()
            assert "clay_oven" in player.majors
            assert player.grain == 2
            assert player.food == 2

    asyncio.run(go())


def test_renovation_can_return_fireplace_for_hearth():
    """翻修格：已有火爐時壁爐可選，選了只付翻修費、火爐退回供應。"""
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["renovation", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.majors = ["fireplace_2"]
    player.has_fireplace = True
    app.game.major_supply.remove("fireplace_2")
    player.clay = 2
    player.reed = 1

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("renovation")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            index = next(i for i, (_l, card_id, _e) in enumerate(items) if card_id == "hearth_4")
            label, _cid, enabled = items[index]
            assert enabled
            assert "歸還火爐" in label
            key = option_key(index - 1)
            await pilot.press(key)
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("enter")
            await pilot.pause()
            assert "hearth_4" in player.majors
            assert "fireplace_2" not in player.majors
            assert player.clay == 0
            assert player.reed == 0

    asyncio.run(go())


def enabled_of(items, card_id):
    return next(enabled for _l, cid, enabled in items if cid == card_id)


def option_key(index: int) -> str:
    from oyster_omelette.tui.shortcuts import option_number

    return option_number(index)
