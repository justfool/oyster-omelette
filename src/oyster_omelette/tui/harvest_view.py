"""收成摘要：收成跑完後給玩家看這次的變化。"""

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Static

from oyster_omelette.game_log import harvest_summary_text


class HarvestSummaryScreen(ModalScreen):
    """收成後跳出。Enter／Esc 關閉。"""

    BINDINGS = [
        Binding("escape", "close", "關閉", show=True),
        Binding("enter", "close", "關閉", show=True),
    ]
    CSS = """
    HarvestSummaryScreen {
        align: center middle;
    }
    #harvest-box {
        width: 68;
        max-width: 90%;
        height: auto;
        min-height: 12;
        max-height: 80%;
        border: heavy $accent;
        padding: 1 2;
        background: $panel;
    }
    #harvest-summary {
        height: auto;
    }
    #harvest-hint {
        color: $text-muted;
        margin-top: 1;
    }
    """

    def __init__(self, game) -> None:
        super().__init__()
        self._game = game

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="harvest-box"):
            yield Static(harvest_summary_text(self._game), id="harvest-summary")
            yield Static("Enter／Esc 關閉", id="harvest-hint")

    def action_close(self) -> None:
        self.dismiss()
