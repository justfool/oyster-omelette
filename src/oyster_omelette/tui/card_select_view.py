"""選卡 modal（master-detail）：左側選項清單、右側即時卡片詳情。

照規格第 5 節：職業／次要發展卡採用「左列表 + 右卡片詳情」的 master-detail
模式。方向鍵／數字快選，Enter 確認，Esc 取消，透過 callback 回傳選到的卡。

read_only 為 True 時只瀏覽（例如 C／V 看手牌、J 看主要發展供應），
Enter 只關閉、不選卡。
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, ScrollableContainer, Vertical
from textual.screen import ModalScreen
from textual.widgets import Static

from oyster_omelette.theme import DEFAULT_THEME, Theme
from oyster_omelette.tui.card_widget import CardWidget
from oyster_omelette.tui.shortcuts import option_number, shortcut_index

PROMPT_ZH: dict[str, str] = {
    "只翻修": "只翻修，不打次要發展。",
    "不打次要發展": "不打出次要發展。",
}

# 主發／次發混列的選單用這格當分隔行，佔一格但不可是選項。
GROUP_HEADER = "__group__"

# 已打出的卡在列表與詳情卡上的標記；詳情面板靠這個前綴判斷要不要標 played。
PLAYED_MARK = "✓"


def group_header(text: str) -> tuple[str, str, bool]:
    """把「主要發展」「次要發展」包成分隔行，卡號欄填 GROUP_HEADER。"""
    return (text, GROUP_HEADER, False)


class CardListModal(ModalScreen):
    """master-detail 選卡／看卡 modal 的共用骨架。

    items 是 (label, card_id|"") 清單。card_id 有值時右側秀那張卡，
    否則秀提示文字。read_only 時 Enter 只關閉、不選卡。
    """

    # 子類（HandScreen／SupplyScreen）要共用這份 CSS；關閉 scoped 讓它全域套用。
    SCOPED_CSS = False

    BINDINGS = [
        Binding("escape", "cancel", "取消", show=True),
        Binding("enter", "confirm", "確認", show=True),
        Binding("l", "toggle_lang", "中/EN", show=True),
        Binding("up", "prev", "上", show=False, priority=True),
        Binding("down", "next", "下", show=False, priority=True),
        Binding("left", "prev", "上", show=False, priority=True),
        Binding("right", "next", "下", show=False, priority=True),
    ]
    CSS = """
    CardListModal {
        align: center middle;
    }
    #card-box {
        width: 60%;
        max-width: 95%;
        height: 70%;
        border: heavy $accent;
        padding: 1 2;
        background: $panel;
    }
    #card-title {
        text-style: bold;
        color: $accent;
        height: 1;
        margin-bottom: 1;
    }
    #card-body {
        height: 1fr;
        overflow: hidden;
    }
    #card-list-wrap {
        width: 26;
        height: 100%;
        overflow-y: auto;
    }
    #card-list {
        width: 1fr;
        height: auto;
    }
    #card-detail {
        width: 1fr;
        height: 1fr;
        padding: 0 1;
        border-left: solid $primary;
        overflow-y: auto;
    }
    #card-hint {
        color: $text-muted;
        margin-top: 1;
    }
    """

    def __init__(
        self,
        title: str,
        items: Sequence[tuple[str, ...]],
        theme: Theme | None,
        *,
        read_only: bool = False,
        on_confirm: Callable[[int], None] | None = None,
    ) -> None:
        super().__init__()
        self._title = title
        # 統一成 (label, card_id, enabled)；兩欄形式視為可選。
        normalized = []
        for item in items:
            if len(item) == 2:
                label, card_id = item
                normalized.append((label, card_id, True))
            else:
                label, card_id, enabled = item
                normalized.append((label, card_id, bool(enabled)))
        self._items = normalized
        self._theme = theme if theme is not None else DEFAULT_THEME
        self._read_only = read_only
        self._on_confirm = on_confirm
        self._index = 0
        self._lang = "zh"

    @property
    def index(self) -> int:
        return self._index

    @property
    def items(self) -> list[tuple[str, str, bool]]:
        return self._items

    def compose(self) -> ComposeResult:
        with Vertical(id="card-box"):
            yield Static(self._title, id="card-title")
            with Horizontal(id="card-body"):
                with ScrollableContainer(id="card-list-wrap"):
                    yield Static(self._list_text(), id="card-list")
                yield Vertical(id="card-detail")
            if self._read_only:
                yield Static(
                    "方向鍵瀏覽　1-9・0・A-Z　Enter／Esc 關閉　L 切換中/EN",
                    id="card-hint",
                )
            else:
                yield Static(
                    "方向鍵選卡　1-9・0・A-Z 快選　Enter 確認　Esc 取消　L 切換中/EN（灰階不可選）",
                    id="card-hint",
                )

    def on_mount(self) -> None:
        if self._items and self._is_header(self._items[self._index]):
            self._move(1)
        self._render_detail()

    def _is_header(self, item: tuple[str, str, bool]) -> bool:
        return item[1] == GROUP_HEADER

    def _move(self, delta: int) -> None:
        length = len(self._items)
        if length < 2:
            return
        index = self._index
        for _ in range(length):
            index = (index + delta) % length
            if not self._is_header(self._items[index]):
                break
        else:
            return
        self._index = index
        self._refresh()

    def _current_enabled(self) -> bool:
        if not self._items:
            return False
        return self._items[self._index][2]

    def _select_index(self, n: int) -> int | None:
        """把「第 n 個可選卡」的快捷編號轉成它在 _items 的真實索引；不存在回 None。"""
        count = -1
        for index, item in enumerate(self._items):
            if self._is_header(item):
                continue
            count += 1
            if count == n:
                return index
        return None

    def _list_text(self) -> str:
        rows = []
        select_no = 0
        for offset, (label, _card_id, enabled) in enumerate(self._items):
            if _card_id == GROUP_HEADER:
                rows.append(f"[dim]── {label} ──[/dim]")
                continue
            mark = "→" if offset == self._index else " "
            row = f"{mark}{option_number(select_no)} {label}"
            rows.append(row if enabled else f"[dim]{row}[/dim]")
            select_no += 1
        return "\n".join(rows)

    def _render_detail(self) -> None:
        detail = self.query_one("#card-detail", Vertical)
        detail.remove_children()
        if not self._items:
            return
        label, card_id, _enabled = self._items[self._index]
        if card_id == GROUP_HEADER:
            detail.mount(Static(label))
            return
        if card_id:
            # 名稱帶 ✓ 前綴的代表已打出，詳情卡也標同樣記號。
            played = label.startswith(PLAYED_MARK)
            detail.mount(
                CardWidget(card_id, self._theme, detail=True, lang=self._lang, played=played)
            )
        else:
            detail.mount(Static(PROMPT_ZH.get(label, label)))

    def action_toggle_lang(self) -> None:
        self._lang = "en" if self._lang == "zh" else "zh"
        self._render_detail()

    def _refresh(self) -> None:
        self.query_one("#card-list", Static).update(self._list_text())
        self._render_detail()
        self.call_after_refresh(self._ensure_cursor_visible)

    def _ensure_cursor_visible(self) -> None:
        """左邊清單比畫面高時，把帶 → 的那一行捲進可視範圍。"""
        if not self.is_attached:
            return
        wrap = self.query_one("#card-list-wrap", ScrollableContainer)
        height = wrap.size.height
        if height <= 0:
            return
        y = self._index
        top = int(wrap.scroll_y)
        if y < top:
            wrap.scroll_to(y=y, animate=False)
        elif y >= top + height:
            wrap.scroll_to(y=max(0, y - height + 1), animate=False)

    def action_prev(self) -> None:
        if not self._items:
            return
        self._move(-1)

    def action_next(self) -> None:
        if not self._items:
            return
        self._move(1)

    def action_confirm(self) -> None:
        if not self._read_only and not self._current_enabled():
            return  # 灰階選項不可選；唯讀畫面不受限，Enter 照樣關閉
        if self._read_only or self._on_confirm is None:
            self.dismiss()
            return
        chosen = self._index
        callback = self._on_confirm
        self.dismiss()
        callback(chosen)

    def action_cancel(self) -> None:
        self.dismiss()

    def on_key(self, event) -> None:
        if event.key in {"up", "left"}:
            self.action_prev()
            event.stop()
            return
        if event.key in {"down", "right"}:
            self.action_next()
            event.stop()
            return
        if event.character:
            n = shortcut_index(event.character)
            if n is None:
                return
            target = self._select_index(n)
            if target is None:
                return
            self._index = target
            self._refresh()
            if not self._read_only and self._current_enabled():
                self.action_confirm()
            event.stop()


class CardSelectionModal(CardListModal):
    """左列表、右詳情的選卡 modal（read_only 為 False）。"""

    def __init__(
        self,
        title: str,
        options: list[tuple[str, str]],
        theme: Theme | None,
        on_confirm: Callable[[int], None],
    ) -> None:
        super().__init__(
            title,
            options,
            theme,
            read_only=False,
            on_confirm=on_confirm,
        )


def card_items(cards: list[str], theme: Theme) -> list[tuple[str, str]]:
    """把一張張卡變成 (中文名, 卡號) 清單。給看手牌用的 modal。"""
    from oyster_omelette.cards import CARDS
    from oyster_omelette.theme import MAJOR_NAMES

    items = []
    for card_id in cards:
        card = CARDS.get(card_id)
        if card is not None:
            items.append((card.name_zh, card_id))
        elif card_id in MAJOR_NAMES:
            items.append((MAJOR_NAMES[card_id], card_id))
        else:
            items.append((card_id, card_id))
    return items


__all__ = ["CardListModal", "CardSelectionModal", "PLAYED_MARK", "card_items", "group_header"]
