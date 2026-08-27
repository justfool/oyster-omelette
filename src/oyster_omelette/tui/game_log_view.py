"""遊戲記錄畫面：把 game.log 上色渲染，F8 開關的 modal。只負責顯示。"""

from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Static

# 玩家 1~4 對應柔和色（player_index 是 0-based），查不到用白字。
PLAYER_COLORS = ("#8FB4D9", "#E89B9B", "#8FBF9A", "#D9C47A")
SYSTEM_COLOR = "#8A8A8A"


def player_color(player_index: int) -> str:
    return PLAYER_COLORS[player_index] if 0 <= player_index < len(PLAYER_COLORS) else "white"


def render_game_log(log: list) -> str:
    """每筆記錄一列：玩家行加 P1 前綴染玩家色，系統列不加 P 用淡色。"""
    if not log:
        return "還沒有記錄。"
    lines = []
    for entry in log:
        player_index, text = entry.player_index, entry.text
        if player_index == -1:
            lines.append(f"[{SYSTEM_COLOR}]{text}[/]")
        else:
            lines.append(f"[{player_color(player_index)}]P{player_index + 1} {text}[/]")
    return "\n".join(lines)


class GameLogScreen(ModalScreen):
    """按 F8 跳出的遊戲記錄。Esc／F8／點一下關閉。"""

    BINDINGS = [
        Binding("escape", "close", "關閉", show=True),
        Binding("f8", "close", "關閉", show=False),
        Binding("enter", "close", "關閉", show=False),
    ]
    CSS = """
    GameLogScreen {
        align: center middle;
    }
    #game-log-box {
        width: 90%;
        height: 70%;
        border: heavy $accent;
        padding: 1 2;
        background: $panel;
    }
    """

    def __init__(self, log: list) -> None:
        super().__init__()
        self._log = log

    def compose(self):
        with VerticalScroll(id="game-log-box"):
            yield Static(render_game_log(self._log) + "\n\nEsc／F8 關閉")

    def on_mount(self) -> None:
        self.query_one("#game-log-box").scroll_end(animate=False)

    def on_click(self) -> None:
        self.dismiss()

    def action_close(self) -> None:
        self.dismiss()
