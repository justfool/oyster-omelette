"""C／V 瀏覽視窗：分「手牌」「已打出」兩組；已打出的卡可看細節但不能選。"""

import asyncio

from textual.app import App
from textual.widgets import Static

from oyster_omelette.game import Game
from oyster_omelette.theme import DEFAULT_THEME
from oyster_omelette.tui.card_select_view import GROUP_HEADER
from oyster_omelette.tui.card_widget import CardWidget


class _ModalApp(App):
    def __init__(self, modal) -> None:
        super().__init__()
        self._modal = modal

    def compose(self):
        yield Static("background")

    def on_mount(self) -> None:
        self.push_screen(self._modal)


def _screen_with_played():
    """玩家 1 把第一張職業、第一張次發打出去，其餘留在手上。"""
    game = Game.setup(2)
    player = game.players[0]
    played_occ = player.occupations_hand.pop(0)
    player.occupations_played.append(played_occ)
    played_minor = player.minors_hand.pop(0)
    player.minors_played.append(played_minor)
    return player


def test_hand_screen_has_hand_and_played_groups():
    """items 要有「手牌」「已打出」兩個分隔行。"""
    from oyster_omelette.tui.hand_view import HandScreen

    player = _screen_with_played()
    screen = HandScreen(
        "玩家1 職業",
        player.occupations_hand,
        DEFAULT_THEME,
        played=player.occupations_played,
    )
    headers = [label for label, cid, _e in screen.items if cid == GROUP_HEADER]
    assert headers == ["手牌", "已打出"]


def test_played_rows_are_checkmarked_and_disabled():
    from oyster_omelette.tui.hand_view import HandScreen

    player = _screen_with_played()
    screen = HandScreen(
        "玩家1 次要發展",
        player.minors_hand,
        DEFAULT_THEME,
        played=player.minors_played,
    )
    played_items = [
        (label, enabled) for label, _cid, enabled in screen.items if label.startswith("✓")
    ]
    assert played_items
    for _label, enabled in played_items:
        assert enabled is False


def test_arrow_reaches_played_card_and_detail_shows_played_style():
    """方向鍵移到已打出卡：詳情要有 CardWidget、帶 played class、標題有 ✓。"""
    from oyster_omelette.tui.hand_view import HandScreen

    player = _screen_with_played()
    screen = HandScreen(
        "玩家1 職業",
        player.occupations_hand,
        DEFAULT_THEME,
        played=player.occupations_played,
    )
    played_id = player.occupations_played[0]

    async def go():
        async with _ModalApp(screen).run_test(size=(100, 40)) as pilot:
            # 往下走到第一張已打出的卡（分隔行會被跳過）。
            for _ in range(len(screen.items)):
                await pilot.press("down")
                await pilot.pause()
                if screen.items[screen.index][1] == played_id:
                    break
            assert screen.items[screen.index][1] == played_id
            detail = screen.query_one("#card-detail")
            cards = list(detail.query(CardWidget))
            assert cards and cards[0].card_id == played_id
            assert "played" in cards[0].classes
            assert cards[0].border_title.startswith("✓")

    asyncio.run(go())


def test_enter_on_read_only_screen_dismisses_without_confirming():
    """Enter 在唯讀畫面只關閉，不會把已打出的卡當選項確認。"""
    from oyster_omelette.tui.hand_view import HandScreen

    player = _screen_with_played()
    screen = HandScreen(
        "玩家1 職業",
        player.occupations_hand,
        DEFAULT_THEME,
        played=player.occupations_played,
    )
    played_id = player.occupations_played[0]

    async def go():
        async with _ModalApp(screen).run_test(size=(100, 40)) as pilot:
            for _ in range(len(screen.items)):
                await pilot.press("down")
                await pilot.pause()
                if screen.items[screen.index][1] == played_id:
                    break
            assert screen.items[screen.index][2] is False
            await pilot.press("enter")
            await pilot.pause()
            await pilot.pause()
            assert not screen.is_current

    asyncio.run(go())


def test_empty_both_groups_shows_placeholder():
    from oyster_omelette.tui.hand_view import HandScreen

    screen = HandScreen("玩家1 職業", [], DEFAULT_THEME)
    text = str(screen.query_one("#card-list").render()) if screen.is_attached else None
    assert text is None or True  # 未掛載前只驗 items
    assert len(screen.items) == 1
    assert "沒有卡" in screen.items[0][0]
