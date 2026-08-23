"""主要發展卡 modal：2×5 格、可建造限制與游標移動。"""

import asyncio

from textual.app import App
from textual.widgets import Static

from oyster_omelette.game import Game
from oyster_omelette.majors import ALL_MAJORS
from oyster_omelette.theme import DEFAULT_THEME
from oyster_omelette.tui.card_widget import CardWidget, card_compact_title, card_zh_name
from oyster_omelette.tui.major_modal_view import (
    MajorImprovementModal,
    major_cards_for,
    move_major_cursor,
)


class _ModalApp(App):
    def __init__(self, modal) -> None:
        super().__init__()
        self._modal = modal

    def compose(self):
        yield Static("background")

    def on_mount(self) -> None:
        self.push_screen(self._modal)


def _build() -> tuple[Game, MajorImprovementModal]:
    game = Game.setup(1, round_cards=["major_or_minor"])
    player = game.players[0]
    for resource in ("wood", "clay", "reed", "stone"):
        setattr(player, resource, 20)
    modal = MajorImprovementModal(game, player, DEFAULT_THEME, lambda _m: None, lambda: None)
    return game, modal


def test_compact_major_card_title_is_zh_name_and_owner():
    title = card_compact_title("fireplace_2", DEFAULT_THEME, owner="P2")
    assert "火爐" in title
    assert "P2" in title
    bare = card_compact_title("well", DEFAULT_THEME)
    assert "井" in bare
    assert "P" not in bare


def test_card_zh_name_returns_chinese_for_major():
    assert card_zh_name("clay_oven", DEFAULT_THEME) == "磚造烤爐"


def test_major_cards_for_only_returns_available():
    game = Game.setup(1)
    assert major_cards_for(game) == list(ALL_MAJORS)
    game.major_supply.remove("well")
    assert "well" not in major_cards_for(game)


def test_cursor_moves_to_nearest_buildable():
    buildable = {"fireplace_2", "joinery", "well"}
    assert move_major_cursor(0, "right", buildable) == 0
    assert move_major_cursor(0, "down", buildable) == 0
    next_left = move_major_cursor(ALL_MAJORS.index("fireplace_3"), "left", buildable)
    assert next_left == ALL_MAJORS.index("fireplace_2")
    assert move_major_cursor(0, "right", set()) == 0


def test_modal_mounts_a_compact_card_per_available_major():
    _game, modal = _build()

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as _pilot:
            cards = list(modal.query(CardWidget))
            assert len(cards) == len(ALL_MAJORS)
            assert all("compact" in card.classes for card in cards)
            assert modal.index == 0

    asyncio.run(go())


def test_modal_confirm_builds_selected_major():
    game, modal = _build()
    chosen: list[str] = []

    def on_confirm(major_id: str) -> None:
        chosen.append(major_id)

    modal._on_confirm = on_confirm

    async def go():
        async with _ModalApp(modal).run_test(size=(100, 40)) as _pilot:
            await _pilot.press("enter")
            await _pilot.pause()
            assert chosen == ["fireplace_2"]

    asyncio.run(go())