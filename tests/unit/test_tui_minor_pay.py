"""TUI：替代費用兩種都付得起時要問付哪一種。"""

import asyncio

from oyster_omelette.board import DEFAULT_ROUND_CARDS
from oyster_omelette.game import Game
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.card_select_view import CardSelectionModal
from oyster_omelette.tui.choice_view import ChoiceScreen


def _a004_app(*, food: int, grain: int) -> OysterOmeletteApp:
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=[*DEFAULT_ROUND_CARDS], minors=[["A004"]])
    app.game.prepare_round()
    player = app.game.players[0]
    player.food = food
    player.grain = grain
    return app


def test_a004_asks_food_or_grain_when_both_affordable():
    app = _a004_app(food=2, grain=1)
    player = app.game.players[0]

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("meeting_place")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            await pilot.press("2")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _picks in app.screen._options]
            assert any("食" in label for label in labels)
            assert any("小麥" in label for label in labels)
            grain_at = next(i for i, label in enumerate(labels) if "小麥" in label)
            from oyster_omelette.tui.shortcuts import option_number

            await pilot.press(option_number(grain_at))
            await pilot.pause()
            assert player.food == 2
            assert player.grain == 0
            assert player.wood == 2

    asyncio.run(go())


def test_a004_skips_pay_menu_when_only_food_affordable():
    app = _a004_app(food=2, grain=0)
    player = app.game.players[0]

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("meeting_place")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            await pilot.press("2")
            await pilot.pause()
            assert not isinstance(app.screen, ChoiceScreen)
            assert player.food == 0
            assert player.wood == 2

    asyncio.run(go())
