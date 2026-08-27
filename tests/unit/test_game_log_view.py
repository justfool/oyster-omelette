"""遊戲記錄畫面：上色渲染與 F8 modal 切換。"""

import asyncio

from oyster_omelette.game_log import LogEntry
from oyster_omelette.tui.app import OysterOmeletteApp
from oyster_omelette.tui.game_log_view import GameLogScreen, render_game_log

PLAYER_HEX = ("#8FB4D9", "#E89B9B", "#8FBF9A", "#D9C47A")


def _entry(player_index: int, text: str) -> LogEntry:
    return LogEntry(player_index, text)


def test_empty_log_shows_natural_hint():
    assert "還沒有記錄" in render_game_log([])


def test_each_player_line_gets_own_color():
    log = [
        _entry(0, "玩家1 → 森林"),
        _entry(1, "玩家2 → 黏土坑"),
        _entry(2, "玩家3 → 釣魚"),
        _entry(3, "玩家4 → 蘆葦灘"),
    ]
    rendered = render_game_log(log)
    lines = rendered.splitlines()
    colors = set(PLAYER_HEX)
    for line in lines:
        matched = [color for color in colors if f"[{color}]" in line]
        assert len(matched) == 1
        colors.discard(matched[0])
    assert not colors
    for name in ("blue", "red", "green", "yellow"):
        assert f"[{name}]" not in rendered


def test_unknown_player_falls_back_to_plain_color():
    rendered = render_game_log([_entry(9, "幽靈")])
    assert "[white]" in rendered
    assert "幽靈" in rendered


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


def test_player_lines_have_p_prefix():
    log = [
        _entry(0, "玩家1 → 森林"),
        _entry(3, "玩家4 → 蘆葦灘"),
    ]
    rendered = render_game_log(log)
    assert "P1" in rendered
    assert "P4" in rendered


def test_player_colors_are_soft_hex_not_rich_names():
    log = [_entry(index, f"玩家{index + 1}") for index in range(4)]
    rendered = render_game_log(log)
    for hex_color in PLAYER_HEX:
        assert f"[{hex_color}]" in rendered, hex_color
    for name in ("blue", "red", "green", "yellow"):
        assert f"[{name}]" not in rendered


def test_system_line_has_no_prefix_and_dim_color():
    rendered = render_game_log([_entry(-1, "—— 第 1 回合 ——")])
    assert "P" not in rendered.replace("——", "")
    assert "#8A8A8A" in rendered or "[dim]" in rendered
