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


def test_a003_lets_player_pick_the_three_occupations(monkeypatch):
    from oyster_omelette.board import DEFAULT_ROUND_CARDS
    from oyster_omelette.tui.card_select_view import CardSelectionModal

    monkeypatch.setattr("random.choice", lambda seq: "A099" if "A099" in seq else seq[0])
    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["meeting_place", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.minors_hand = ["A003"]
    player.occupations_hand = ["A116", "A121", "A117", "A099"]
    player.wood = 1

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
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            title = str(app.screen._title)
            assert "裁紙刀" in title
            await pilot.press("2")
            await pilot.pause()
            await pilot.press("2")
            await pilot.pause()
            await pilot.press("2")
            await pilot.pause()
            assert "A116" in player.occupations_hand
            assert "A099" in player.occupations_played
            assert "A116" not in player.occupations_played

    asyncio.run(go())


def test_a023_lets_player_pick_stone_oven():
    from oyster_omelette.board import DEFAULT_ROUND_CARDS
    from oyster_omelette.tui.card_select_view import GROUP_HEADER, CardSelectionModal
    from oyster_omelette.tui.shortcuts import option_number

    app = OysterOmeletteApp()
    app.game = Game.setup(1, round_cards=["western_quarry", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.minors_played = ["A023"]
    player.clay = 3
    player.stone = 1

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("western_quarry")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            select_no = 0
            for _label, card_id, _enabled in items:
                if card_id == GROUP_HEADER:
                    continue
                if card_id == "stone_oven":
                    break
                select_no += 1
            else:
                raise AssertionError("石爐應可選")
            await pilot.press(option_number(select_no))
            await pilot.pause()
            assert "stone_oven" in player.majors
            assert "clay_oven" not in player.majors

    asyncio.run(go())


def test_a150_lets_holder_pick_stable_instead_of_room():
    from oyster_omelette.tui.farm_view import FarmScreen
    from oyster_omelette.tui.shortcuts import option_number

    app = OysterOmeletteApp()
    app.game = Game.setup(4)
    app.game.prepare_round()
    player = app.game.players[0]
    player.occupations_played = ["A150"]
    player.wood = 5
    player.reed = 2

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("day_laborer")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            board.select_space("traveling_players")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _v in app.screen._options]
            stable = next(i for i, label in enumerate(labels) if "畜舍" in label)
            await pilot.press(option_number(stable))
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            app.screen.grid.cursor = (0, 1)
            await pilot.press("enter")
            await pilot.pause()
            assert player.farm.room_count() == 2
            assert player.farm.cell(0, 1).stable
            assert player.wood == 3

    asyncio.run(go())


def test_a027_lets_player_pick_stone_oven():
    from oyster_omelette.board import DEFAULT_ROUND_CARDS
    from oyster_omelette.tui.shortcuts import option_number

    app = OysterOmeletteApp()
    app.game = Game.setup(2, round_cards=["major_or_minor", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.majors = ["fireplace_2", "hearth_4"]
    player.has_fireplace = True
    player.minors_hand = ["A027"]
    player.clay = 1
    player.stone = 1

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("major_or_minor")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            from oyster_omelette.tui.card_select_view import GROUP_HEADER, CardSelectionModal

            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            select_no = 0
            for _label, card_id, _enabled in items:
                if card_id == GROUP_HEADER:
                    continue
                if card_id == "A027":
                    break
                select_no += 1
            else:
                raise AssertionError("設爐地應可選")
            await pilot.press(option_number(select_no))
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _v in app.screen._options]
            stone = next(i for i, label in enumerate(labels) if "石爐" in label)
            await pilot.press(option_number(stone))
            await pilot.pause()
            assert "stone_oven" in player.majors
            assert "clay_oven" not in player.majors

    asyncio.run(go())


def test_a082_lets_player_pick_the_clay_pile():
    from oyster_omelette.tui.shortcuts import option_number

    app = OysterOmeletteApp()
    app.game = Game.setup(1)
    app.game.prepare_round()
    player = app.game.players[0]
    player.minors_played = ["A082"]
    app.game.space("forest").accumulated = 4
    app.game.space("clay_pit").accumulated = 4

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("day_laborer")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _v in app.screen._options]
            clay = next(i for i, label in enumerate(labels) if "黏土" in label)
            await pilot.press(option_number(clay))
            await pilot.pause()
            assert player.clay == 1
            assert player.wood == 0
            assert app.game.space("clay_pit").accumulated == 3
            assert app.game.space("forest").accumulated == 4

    asyncio.run(go())


def test_a095_lets_player_pick_stone_oven():
    from oyster_omelette.tui.card_select_view import GROUP_HEADER, CardSelectionModal
    from oyster_omelette.tui.shortcuts import option_number

    app = OysterOmeletteApp()
    app.game = Game.setup(1)
    app.game.prepare_round()
    player = app.game.players[0]
    player.occupations_played = ["A095"]
    player.clay = 3
    player.stone = 1
    app.game.space("fishing").accumulated = 2

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("fishing")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            select_no = 0
            for _label, card_id, _enabled in items:
                if card_id == GROUP_HEADER:
                    continue
                if card_id == "stone_oven":
                    break
                select_no += 1
            else:
                raise AssertionError("石爐應可選")
            await pilot.press(option_number(select_no))
            await pilot.pause()
            assert "stone_oven" in player.majors
            assert "fireplace_2" not in player.majors

    asyncio.run(go())


def test_a097_lets_player_pick_the_free_occupation():
    from oyster_omelette.board import DEFAULT_ROUND_CARDS
    from oyster_omelette.tui.card_select_view import CardSelectionModal
    from oyster_omelette.tui.shortcuts import option_number

    app = OysterOmeletteApp()
    app.game = Game.setup(1, round_cards=["sow_and_or_bake", *DEFAULT_ROUND_CARDS])
    app.game.prepare_round()
    player = app.game.players[0]
    player.occupations_played = ["A097"]
    player.occupations_hand = ["A116", "A117"]
    player.grain = 1
    player.majors = ["fireplace_2"]
    player.has_fireplace = True

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("sow_and_or_bake")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            labels = [label for label, _p in app.screen._options]
            bake = next(i for i, label in enumerate(labels) if label.startswith("只烤"))
            await pilot.press(option_number(bake))
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            select_no = 0
            for _label, card_id, _enabled in items:
                if card_id == "A117":
                    break
                select_no += 1
            else:
                raise AssertionError("A117 應可選")
            await pilot.press(option_number(select_no))
            await pilot.pause()
            assert "A117" in player.occupations_played
            assert "A116" in player.occupations_hand

    asyncio.run(go())


def test_a128_lets_holder_pick_room_cell():
    from oyster_omelette.farmyard import CellKind
    from oyster_omelette.tui.farm_view import FarmScreen

    app = OysterOmeletteApp()
    app.game = Game.setup(3)
    app.game.prepare_round()
    player = app.game.players[0]
    player.occupations_played = ["A128"]
    player.farm.cell(0, 0).kind = CellKind.CLAY_ROOM
    player.farm.cell(1, 0).kind = CellKind.CLAY_ROOM
    player.clay = 4
    player.reed = 2

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("forest")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            board.select_space("reed_bank")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            app.screen.grid.cursor = (2, 0)
            await pilot.press("enter")
            await pilot.pause()
            assert player.farm.cell(2, 0).kind == CellKind.CLAY_ROOM
            assert player.farm.cell(0, 1).kind == CellKind.EMPTY

    asyncio.run(go())


def test_a149_lets_player_pick_room_cell():
    from oyster_omelette.farmyard import CellKind
    from oyster_omelette.tui.farm_view import FarmScreen

    app = OysterOmeletteApp()
    app.game = Game.setup(4)
    app.game.prepare_round()
    player = app.game.players[0]
    player.occupations_played = ["A149"]
    player.wood = 10
    player.reed = 2

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("traveling_players")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, FarmScreen)
            app.screen.grid.cursor = (2, 0)
            await pilot.press("enter")
            await pilot.pause()
            assert player.farm.cell(2, 0).kind == CellKind.WOOD_ROOM
            assert player.farm.cell(0, 1).kind == CellKind.EMPTY
            assert player.farm.room_count() == 3
            assert player.wood == 5

    asyncio.run(go())


def test_a152_lets_player_pick_occupation_at_return_home():
    from oyster_omelette.tui.card_select_view import CardSelectionModal
    from oyster_omelette.tui.shortcuts import option_number

    app = OysterOmeletteApp()
    app.game = Game.setup(1)
    app.game.prepare_round()
    player = app.game.players[0]
    player.occupations_played = ["A152"]
    player.occupations_hand = ["A116", "A117"]
    player.food = 3

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            board = app.query_one("#board")
            board.select_space("day_laborer")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            board.select_space("forest")
            board.sync_selection()
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            select_no = 0
            for _label, card_id, _enabled in items:
                if card_id == "A117":
                    break
                select_no += 1
            else:
                raise AssertionError("A117 應可選")
            await pilot.press(option_number(select_no))
            await pilot.pause()
            assert "A117" in player.occupations_played
            assert "A116" in player.occupations_hand

    asyncio.run(go())


def test_a151_lets_player_pick_stone_oven_on_empty_space():
    from oyster_omelette.tui.card_select_view import GROUP_HEADER, CardSelectionModal
    from oyster_omelette.tui.shortcuts import option_number

    app = OysterOmeletteApp()
    app.game = Game.setup(1)
    app.game.prepare_round()
    player = app.game.players[0]
    player.occupations_played = ["A151"]
    player.clay = 3
    player.stone = 1
    player.unplaced_workers = 0
    app.game.board.revealed_round_cards = ["fences", "major_or_minor", "sheep", "sow_and_or_bake"]
    for sid in ("fences", "major_or_minor", "sheep", "sow_and_or_bake"):
        if app.game.space(sid) is None:
            app.game.board.add_space(sid)
        app.game.space(sid).occupant = 0
    app.game.space("major_or_minor").occupant = None

    async def go():
        async with app.run_test(size=(140, 40)) as pilot:
            await pilot.pause()
            await pilot.press("r")
            await pilot.pause()
            assert isinstance(app.screen, ChoiceScreen)
            await pilot.press("1")
            await pilot.pause()
            assert isinstance(app.screen, CardSelectionModal)
            items = app.screen.items
            select_no = 0
            for _label, card_id, _enabled in items:
                if card_id == GROUP_HEADER:
                    continue
                if card_id == "stone_oven":
                    break
                select_no += 1
            else:
                raise AssertionError("石爐應可選")
            await pilot.press(option_number(select_no))
            await pilot.pause()
            assert "stone_oven" in player.majors
            assert "fireplace_2" not in player.majors

    asyncio.run(go())
