"""遊戲記錄畫面：上色渲染與 F8 modal 切換。"""

import asyncio

from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.game_log_view import GameLogScreen, render_game_log


def test_empty_log_shows_natural_hint():
    assert "還沒有記錄" in render_game_log([])


def test_each_player_line_gets_own_color():
    log = [
        (0, "玩家1 → 森林"),
        (1, "玩家2 → 黏土坑"),
        (2, "玩家3 → 釣魚"),
        (3, "玩家4 → 蘆葦灘"),
    ]
    rendered = render_game_log(log)
    lines = rendered.splitlines()
    colors = {"blue", "red", "green", "yellow"}
    for line in lines:
        matched = [color for color in colors if f"[{color}]" in line]
        assert len(matched) == 1
        colors.discard(matched[0])
    assert not colors


def test_unknown_player_falls_back_to_plain_color():
    rendered = render_game_log([(9, "幽靈")])
    assert "[white]幽靈[/]" in rendered


def test_app_f8_toggles_game_log_modal():
    app = OysterOmeletteApp()

    async def go():
        async with app.run_test(size=(140, 44)) as pilot:
            await pilot.press("f8")
            await pilot.pause()
            assert isinstance(app.screen, GameLogScreen)
            await pilot.press("f8")
            await pilot.pause()
            assert not isinstance(app.screen, GameLogScreen)

    asyncio.run(go())
