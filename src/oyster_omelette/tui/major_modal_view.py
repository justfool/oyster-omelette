"""主要發展卡 modal：2×5 精簡卡格，只選「付得起、還在供應」的卡。

照規格第 4 節：主要發展卡不常駐主畫面，改以快捷鍵或行動觸發 Modal。
已蓋的卡由持有者標示；游標只能在可建造的卡之間移動。Esc 取消。
"""

from __future__ import annotations

from collections.abc import Callable

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Grid, Vertical
from textual.screen import ModalScreen
from textual.widgets import Static

from oyster_omelette.majors import ALL_MAJORS, can_take_major
from oyster_omelette.theme import DEFAULT_THEME, MAJOR_NAMES, Theme
from oyster_omelette.tui.card_widget import CardWidget

MAJOR_COLS = 5
MAJOR_ROWS = 2


def _owner_of(major_id: str, players) -> int | None:
    for index, player in enumerate(players):
        if major_id in player.majors:
            return index
    return None


def major_cards_for(game) -> list[str]:
    """供應區還有的主要發展，照固定順序排（10 格填滿）。"""
    return [major_id for major_id in ALL_MAJORS if major_id in game.major_supply]


def major_grid_index(major_id: str) -> int:
    return ALL_MAJORS.index(major_id)


def move_major_cursor(index: int, direction: str, buildable: set[str]) -> int:
    """在 2×5 格上走，找到下一張可建造的卡；找不到就停在原地。"""
    if not buildable:
        return index
    current = ALL_MAJORS[index]
    if current in buildable:
        candidates = _directional_candidates(index, direction)
    else:
        candidates = list(range(len(ALL_MAJORS)))
    for candidate in candidates:
        if ALL_MAJORS[candidate] in buildable:
            return candidate
    return index


def _directional_candidates(index: int, direction: str) -> list[int]:
    row, col = divmod(index, MAJOR_COLS)
    steps = list(range(1, MAJOR_COLS * MAJOR_ROWS + 1))
    if direction == "left":
        order = [col - s for s in steps]
        return [_wrap(row, c) for c in order]
    if direction == "right":
        order = [col + s for s in steps]
        return [_wrap(row, c) for c in order]
    if direction == "up":
        order = [row - s for s in range(1, MAJOR_ROWS + 1)]
        return [_wrap(r, col) for r in order]
    order = [row + s for s in range(1, MAJOR_ROWS + 1)]
    return [_wrap(r, col) for r in order]


def _wrap(row: int, col: int) -> int:
    col %= MAJOR_COLS
    row %= MAJOR_ROWS
    return row * MAJOR_COLS + col


class MajorImprovementModal(ModalScreen):
    """2×5 主要發展格。Enter 建造，Esc／0 取消。"""

    BINDINGS = [
        Binding("enter", "confirm", "確認", show=True),
        Binding("escape", "cancel", "取消", show=True),
        Binding("up", "move_up", "上", show=False),
        Binding("down", "move_down", "下", show=False),
        Binding("left", "move_left", "左", show=False),
        Binding("right", "move_right", "右", show=False),
        Binding("0", "cancel", "取消", show=False),
    ]
    CSS = """
    MajorImprovementModal {
        align: center middle;
    }
    #major-box {
        width: 80;
        max-width: 90%;
        height: auto;
        max-height: 90%;
        border: heavy $accent;
        padding: 1 2;
        background: $panel;
    }
    #major-title {
        text-style: bold;
        color: $accent;
        height: 1;
        margin-bottom: 1;
    }
    #major-grid {
        layout: grid;
        grid-size: 5 2;
        grid-columns: 14 14 14 14 14;
        grid-rows: 4 4;
        grid-gutter: 0 1;
        height: auto;
    }
    #major-hint {
        color: $text-muted;
        margin-top: 1;
    }
    CardWidget.taken {
        opacity: 40%;
    }
    """

    def __init__(
        self,
        game,
        player,
        theme: Theme | None,
        on_confirm: Callable[[str], None],
        on_cancel: Callable[[], None] | None = None,
    ) -> None:
        super().__init__()
        self._game = game
        self._player = player
        self._look = theme if theme is not None else DEFAULT_THEME
        self._on_confirm = on_confirm
        self._on_cancel = on_cancel
        self._index = first_buildable_index(game)

    @property
    def index(self) -> int:
        return self._index

    @property
    def buildable(self) -> set[str]:
        supply = self._game.major_supply
        return {mid for mid in ALL_MAJORS if mid in supply and can_take_major(self._player, supply, mid)}

    def compose(self) -> ComposeResult:
        with Vertical(id="major-box"):
            yield Static("主要發展卡", id="major-title")
            yield Grid(id="major-grid")
            yield Static("", id="major-hint")

    def on_mount(self) -> None:
        self._fill_grid()
        self.sync_selection()

    def _fill_grid(self) -> None:
        buildable = self.buildable
        grid = self.query_one("#major-grid", Grid)
        grid.remove_children()
        for major_id in ALL_MAJORS:
            if major_id not in self._game.major_supply:
                continue
            owner = _owner_of(major_id, self._game.players)
            selected = major_id in buildable and ALL_MAJORS.index(major_id) == self._index
            grid.mount(
                CardWidget(
                    major_id,
                    self._look,
                    selected=selected,
                    compact=True,
                    owner=None if owner is None else f"P{owner + 1}",
                )
            )
        buildable_names = "、".join(
            MAJOR_NAMES.get(m_id, m_id) for m_id in ALL_MAJORS if m_id in buildable
        ) or "（沒有一張付得起）"
        self.query_one("#major-hint", Static).update(
            f"可建造：{buildable_names}\n方向鍵選卡　Enter 建造　Esc 取消"
        )

    def sync_selection(self) -> None:
        buildable = self.buildable
        if not buildable:
            return
        for card in self.query(CardWidget):
            chosen = (
                card.card_id in buildable
                and ALL_MAJORS.index(card.card_id) == self._index
            )
            card.set_class(chosen, "selected")

    def _move(self, direction: str) -> None:
        self._index = move_major_cursor(self._index, direction, self.buildable)
        self.sync_selection()

    def action_move_up(self) -> None:
        self._move("up")

    def action_move_down(self) -> None:
        self._move("down")

    def action_move_left(self) -> None:
        self._move("left")

    def action_move_right(self) -> None:
        self._move("right")

    def action_confirm(self) -> None:
        buildable = self.buildable
        major_id = ALL_MAJORS[self._index]
        if major_id not in buildable:
            return
        callback = self._on_confirm
        self.dismiss()
        callback(major_id)

    def action_cancel(self) -> None:
        self.dismiss()
        if self._on_cancel:
            self._on_cancel()


def first_buildable_index(game) -> int:
    """游標起始：供應區裡第一張卡的格子位置。"""
    for major_id in ALL_MAJORS:
        if major_id in game.major_supply:
            return ALL_MAJORS.index(major_id)
    return 0


__all__ = [
    "MAJOR_COLS",
    "MAJOR_ROWS",
    "MajorImprovementModal",
    "major_cards_for",
    "move_major_cursor",
]