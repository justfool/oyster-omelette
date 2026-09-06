"""計分表彈窗：全部玩家分項一起看。"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Static

from oyster_omelette.game_log import plain_game_log
from oyster_omelette.scoring import score_player

# 展示順序 + 中文標題。與 score_player 回傳的 key 對齊。
ROWS: tuple[tuple[str, str], ...] = (
    ("fields", "農田"),
    ("pastures", "牧場"),
    ("grain", "小麥"),
    ("vegetables", "蔬菜"),
    ("sheep", "綿羊"),
    ("wild_boar", "野豬"),
    ("cattle", "牛隻"),
    ("unused", "空地"),
    ("fenced_stables", "牧場馬廄"),
    ("rooms", "磚屋／石屋"),
    ("family", "農夫"),
    ("begging", "乞討"),
    ("majors", "主要發展"),
    ("cards", "職業／次要"),
    ("total", "總分"),
    ("leftover", "剩餘建材"),
)


def score_table_text(game) -> str:
    scores = [score_player(player) for player in game.players]
    widths = [max(2, len(f"P{i + 1}") + 2) for i in range(len(scores))]
    head = "項目".ljust(10) + "".join(f"P{i + 1}".rjust(widths[i]) for i in range(len(scores)))
    lines = [head, "─" * (10 + sum(widths))]
    for key, label in ROWS:
        row = label.ljust(10)
        for index, detail in enumerate(scores):
            value = detail.get(key, 0)
            cell = f"{value:+d}" if key != "leftover" else f"{value}"
            row += cell.rjust(widths[index])
        if key == "total":
            lines.append("─" * (10 + sum(widths)))
        lines.append(row)
    return "\n".join(lines)


def record_dir() -> Path:
    return Path("logs")


def default_record_path(when: datetime | None = None) -> Path:
    stamp = (when or datetime.now()).strftime("%Y%m%d-%H%M%S")
    return record_dir() / f"oyster-{stamp}.txt"


def game_record_text(game, when: datetime | None = None) -> str:
    stamp = (when or datetime.now()).strftime("%Y-%m-%d %H:%M")
    return "\n".join(
        [
            "oyster-omelette 紀錄",
            f"時間 {stamp}",
            f"人數 {len(game.players)}",
            "",
            score_table_text(game),
            "",
            "—— 遊戲記錄 ——",
            plain_game_log(game.log),
        ]
    )


def save_game_record(game, path: Path | None = None, when: datetime | None = None) -> Path:
    dest = path if path is not None else default_record_path(when)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(game_record_text(game, when), encoding="utf-8")
    return dest


class ScoreScreen(ModalScreen):
    """計分表。遊戲結束時當結算畫面，Enter／點擊不會關掉。"""

    BINDINGS = [
        Binding("escape", "close", "關閉", show=True),
        Binding("s", "maybe_close", "關閉", show=False),
        Binding("enter", "maybe_close", "關閉", show=False),
        Binding("l", "save_log", "存記錄", show=False),
    ]
    CSS = """
    ScoreScreen {
        align: center middle;
    }
    #score-box {
        width: 68;
        max-width: 90%;
        height: auto;
        min-height: 22;
        max-height: 80%;
        border: heavy $accent;
        padding: 1 2;
        background: $panel;
    }
    #score-title {
        text-style: bold;
        color: $accent;
        height: 1;
        margin-bottom: 1;
    }
    #score-table {
        height: auto;
    }
    #score-hint {
        color: $text-muted;
        margin-top: 1;
    }
    """

    def __init__(self, game, final: bool = False) -> None:
        super().__init__()
        self._game = game
        self._final = final

    def compose(self) -> ComposeResult:
        title = "結算" if self._final else "計分表"
        hint = "遊戲結束。L 存記錄　Esc 關閉　Q 離開" if self._final else "Esc／S 關閉"
        with VerticalScroll(id="score-box"):
            yield Static(title, id="score-title")
            yield Static(score_table_text(self._game), id="score-table")
            yield Static(hint, id="score-hint")

    def on_click(self) -> None:
        if not self._final:
            self.dismiss()

    def action_maybe_close(self) -> None:
        if not self._final:
            self.dismiss()

    def action_close(self) -> None:
        self.dismiss()

    def action_save_log(self) -> None:
        if not self._final:
            return
        dest = save_game_record(self._game)
        self.query_one("#score-hint", Static).update(f"已存 {dest}")


__all__ = [
    "ROWS",
    "ScoreScreen",
    "default_record_path",
    "game_record_text",
    "record_dir",
    "save_game_record",
    "score_table_text",
]
