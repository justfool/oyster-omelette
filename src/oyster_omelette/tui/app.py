"""終端畫面。規則在 game / farmyard，這裡只負責顯示與按鍵。"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict

from textual.app import ActionParseResult, App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, ScrollableContainer
from textual.dom import DOMNode
from textual.screen import ModalScreen
from textual.widgets import Footer, Header, Static

from oyster_omelette.effects import plow_choice_cells
from oyster_omelette.game import Game
from oyster_omelette.harvest import FeedPlan, is_harvest_round
from oyster_omelette.majors import ALL_MAJORS, COSTS, CraftPlan, owns
from oyster_omelette.net import DEFAULT_PORT, LocalWsServer, RemoteGameClient
from oyster_omelette.picks import (
    CardPicks,
    CookPicks,
    ExpandPicks,
    FieldPicks,
    PicksLike,
    merge_picks,
    space_options,
)
from oyster_omelette.session import GameClient, GameServer, Result
from oyster_omelette.theme import DEFAULT_THEME, Theme, load_theme
from oyster_omelette.tui.board_view import BoardView
from oyster_omelette.tui.card_select_view import CardSelectionModal
from oyster_omelette.tui.choice_view import ChoiceScreen
from oyster_omelette.tui.debug_log import TraceLog, action_line, key_line
from oyster_omelette.tui.farm_view import (
    FarmCellWidget,
    FarmGrid,
    FarmScreen,
    all_farms_text,
    cell_mark,
    farm_text,
    legal_a001_stable_cells,
    legal_cells_for,
    legal_plow_cells,
    legal_room_cells,
    legal_sow_cells,
    legal_stable_cells,
    minimap_farm,
    minimap_text,
    should_show_farm_detail,
)
from oyster_omelette.tui.game_log_view import GameLogScreen
from oyster_omelette.tui.goods_view import (
    GoodsBar,
    all_goods_text,
    card_zh,
    cards_text,
    goods_text,
)
from oyster_omelette.tui.hand_view import HandScreen
from oyster_omelette.tui.harvest_view import HarvestSummaryScreen
from oyster_omelette.tui.score_view import ScoreScreen
from oyster_omelette.tui.spaces import (
    NEEDS_CELL,
    RESERVED_KEYS,
    SPACE_KEYS,
    ActionSpaceWidget,
    board_slots,
    inspect_text,
    selection_summary,
)
from oyster_omelette.tui.supply_view import SupplyScreen

# 舊測試仍從這裡匯入這些名稱。
__all__ = [
    "NEEDS_CELL",
    "OysterOmeletteApp",
    "SPACE_KEYS",
    "all_farms_text",
    "all_goods_text",
    "board_text",
    "card_zh",
    "cards_text",
    "cell_mark",
    "farm_text",
    "god_panel",
    "goods_text",
    "legal_cells_for",
    "main",
    "minimap_farm",
    "minimap_text",
    "should_show_farm_detail",
]


class InspectScreen(ModalScreen):
    """按 I 跳出的格子說明。Esc／I／點一下關閉。"""

    BINDINGS = [
        Binding("escape", "close", "關閉", show=True),
        Binding("i", "close", "關閉", show=False),
        Binding("enter", "close", "關閉", show=False),
    ]
    CSS = """
    InspectScreen {
        align: center middle;
    }
    #inspect-box {
        width: 62;
        max-width: 80%;
        height: auto;
        border: heavy $accent;
        padding: 1 2;
        background: $panel;
    }
    """

    def __init__(self, text: str) -> None:
        super().__init__()
        self._text = text

    def compose(self) -> ComposeResult:
        yield Static(self._text + "\n\nEsc／I 關閉", id="inspect-box")

    def on_click(self) -> None:
        self.dismiss()

    def action_close(self) -> None:
        self.dismiss()


def _theme(theme: Theme | None) -> Theme:
    return theme if theme is not None else DEFAULT_THEME


def _selected_label(widget: object) -> str:
    """給一個帶著 .selected 的元件，找出它對應哪個格子／農場格。"""
    if hasattr(widget, "slot") and widget.slot.space_id:
        return widget.slot.space_id
    if hasattr(widget, "slot"):
        return widget.slot.identity
    if hasattr(widget, "row") and hasattr(widget, "col"):
        return f"({widget.row},{widget.col})"
    return type(widget).__name__


def _space_line(key: str, game: Game, space_id: str, theme: Theme) -> str:
    space = game.space(space_id)
    pile = f" ×{space.accumulated}" if space and space.accumulated else ""
    who = f" [{space.occupant + 1}]" if space and space.occupant is not None else ""
    return f"{key} {theme.space_caption(space_id)}{pile}{who}"


def _as_columns(items: list[str], columns: int = 2, width: int = 28) -> str:
    if not items:
        return ""
    rows = []
    for start in range(0, len(items), columns):
        chunk = items[start : start + columns]
        padded = [item.ljust(width) for item in chunk[:-1]]
        padded.append(chunk[-1])
        rows.append("".join(padded).rstrip())
    return "\n".join(rows)


def board_text(game: Game, theme: Theme | None = None, columns: int = 2) -> str:
    look = _theme(theme)
    items = []
    for index, space_id in enumerate(game.board.spaces):
        key = SPACE_KEYS[index] if index < len(SPACE_KEYS) else "?"
        items.append(_space_line(key, game, space_id, look))
    return _as_columns(items, columns=columns)


def occupation_options(game, player, space_id: str, theme: Theme | None = None):
    """職業手牌全部列出；付不起費用或前提不符的帶 enabled=False。"""
    from oyster_omelette.cards import can_play_occupation

    look = _theme(theme)
    return [
        (card_zh(card_id, look), card_id, can_play_occupation(player, card_id, game, space_id))
        for card_id in player.occupations_hand
    ]


def minor_options(game, player, theme: Theme | None = None):
    """不打次要＋全部次要手牌；打不出的帶 enabled=False。"""
    from oyster_omelette.cards import can_play_minor

    look = _theme(theme)
    options = [("不打次要發展", "", True)]
    options.extend(
        (card_zh(card_id, look), card_id, can_play_minor(player, card_id, game))
        for card_id in player.minors_hand
    )
    return options


def improvement_options(game, player, theme: Theme | None = None, space_id: str = "major_or_minor"):
    """發展技術／翻修：主要發展一組、次要發展一組分開列，付不起的帶 enabled=False。"""
    from oyster_omelette.cards import can_play_minor
    from oyster_omelette.effects import (
        can_afford_renovate,
        can_take_after_renovate,
        renovate_cost_text,
    )
    from oyster_omelette.majors import ALL_MAJORS, can_take_major, owns
    from oyster_omelette.tui.card_select_view import group_header

    look = _theme(theme)
    options = [group_header("主要發展")]
    after_renovate = space_id == "renovation"
    return_fireplace = owns(player, "fireplace")
    for major_id in ALL_MAJORS:
        if major_id not in game.major_supply:
            continue
        if after_renovate:
            enabled = can_take_after_renovate(
                player,
                lambda major_id=major_id: can_take_major(player, game.major_supply, major_id),
            )
        else:
            enabled = can_take_major(player, game.major_supply, major_id)
        label = card_zh(major_id, look)
        if major_id.startswith("hearth") and return_fireplace:
            label = f"{label}（歸還火爐）"
        options.append((label, major_id, enabled))
    options.append(group_header("次要發展"))
    for card_id in player.minors_hand:
        if after_renovate:
            enabled = can_take_after_renovate(
                player, lambda card_id=card_id: can_play_minor(player, card_id, game)
            )
        else:
            enabled = can_play_minor(player, card_id, game)
        options.append((card_zh(card_id, look), card_id, enabled))
    if space_id == "renovation":
        cost = renovate_cost_text(player)
        label = f"只翻修（{cost}）" if cost else "只翻修"
        options.append((label, "", can_afford_renovate(player)))
    return options


# 打出時立刻犁田／蓋廄，畫面要先選格。
PLAY_PLOW_CARDS = frozenset({"A002", "A020"})
PLAY_STABLE_CARDS = frozenset({"A001"})
CELL_OPTIONAL = {
    "A017": ("plow", 1),
    "A018": ("plow", 2),
    "A015": ("stable", 1),
    "A091": ("plow", 1),
    "A090": ("plow", 1),
    "B089": ("stable", 1),
    "B019": ("plow", 1),
    "A019": ("plow", 1),
    "ROUND_STABLE": ("stable", 1),
}

CUSTOM_FEED = object()

_FEED_COUNT_STEPS = (
    ("grain", "小麥"),
    ("vegetable", "蔬菜"),
    ("sheep", "羊"),
    ("wild_boar", "野豬"),
    ("cattle", "牛"),
)


def feed_count_options(label: str, count: int) -> list[tuple[str, int]]:
    """逐項指定要用掉幾份：0 到手上數量。"""
    options = [(f"不用{label}", 0)]
    for used in range(1, count + 1):
        options.append((f"用 {used} {label}", used))
    return options


def bake_grain_options(count: int) -> list[tuple[str, FieldPicks]]:
    """烤幾顆小麥的選項：第一項維持預設烤光，再列只烤 k 顆與不烤。"""
    options = [(f"烤光 {count} 顆", FieldPicks(bake=True, bake_grain=None))]
    for grains in range(1, count):
        options.append((f"只烤 {grains} 顆", FieldPicks(bake=True, bake_grain=grains)))
    options.append(("不烤", FieldPicks(bake=False)))
    return options


def god_panel(game: Game, theme: Theme | None = None) -> str:
    look = _theme(theme)
    upcoming = game.upcoming_round_cards()
    future = " → ".join(card_zh(card, look) for card in upcoming) or "（沒了）"
    supply = ",".join(card_zh(card, look) for card in game.major_supply) or "空"
    lines = [
        "【上帝模式】",
        f"即將翻開：{future}",
        f"主要發展：{supply}",
    ]
    for index, info in enumerate(game.hidden_info()):
        jobs = "、".join(card_zh(card, look) for card in info["occupations"]) or "無"
        mins = "、".join(card_zh(card, look) for card in info["minors"]) or "無"
        lines.append(f"P{index + 1} 職業手牌：{jobs}")
        lines.append(f"P{index + 1} 次要發展手牌：{mins}")
    return "\n".join(lines)


class OysterOmeletteApp(App):
    TITLE = "oyster-omelette"
    SUB_TITLE = "農家樂（修訂版）"
    CSS = """
    Screen {
        layout: vertical;
    }
    #status {
        height: auto;
        min-height: 1;
        max-height: 3;
        padding: 0 1;
    }
    #goods {
        height: auto;
    }
    #main {
        height: 1fr;
    }
    #minimap {
        border: round green;
        padding: 0 1;
        width: 22;
    }
    #inspect {
        border: round $primary;
        padding: 0 1;
        height: auto;
        min-height: 5;
        max-height: 12;
    }
    #debug {
        display: none;
        border: round $error 60%;
        height: auto;
        max-height: 14;
    }
    #debug.shown {
        display: block;
    }
    #debug #debug-text {
        height: auto;
    }
    .player-tag {
        width: 5;
        height: 3;
        content-align: center middle;
    }
    .card-line {
        height: 1;
        color: $text-muted;
    }
    """
    BINDINGS = [
        Binding("q", "quit", "離開"),
        Binding("p", "prepare", "準備"),
        Binding("r", "go_home", "回家／自動收成"),
        Binding("h", "harvest_menu", "手動收成", show=False),
        Binding("s", "show_score", "計分"),
        Binding("question_mark", "help", "按鍵"),
        Binding("g", "toggle_god", "上帝", show=False),
        Binding("n", "next_actor", "換操作者", show=False),
        Binding("tab", "cycle_next", "下一格", show=False, priority=True),
        Binding("shift+tab", "cycle_prev", "上一格", show=False, priority=True),
        Binding("m", "toggle_farm", "農場"),
        Binding("t", "cycle_theme", "主題", show=False),
        Binding("enter", "place_selected", "放工人"),
        Binding("space", "place_selected", "放工人", show=False),
        Binding("i", "inspect", "格子"),
        Binding("d", "inspect", "格子", show=False),
        Binding("c", "show_occupations", "職業手牌"),
        Binding("j", "show_supply", "主要發展"),
        Binding("v", "show_minors", "次要發展"),
        Binding("u", "use_card", "使用卡", show=False),
        Binding("up", "move_up", "上", show=False),
        Binding("down", "move_down", "下", show=False),
        Binding("left", "move_left", "左", show=False),
        Binding("right", "move_right", "右", show=False),
        Binding("escape", "cancel_pending", "取消", show=False),
        Binding("f8", "toggle_game_log", "記錄", show=False),
        Binding("f9", "toggle_debug", "除錯軌跡", show=False),
    ]

    def __init__(
        self,
        theme: Theme | None = None,
        trace_path: str | None = None,
        *,
        occupations: list[list[str]] | None = None,
        minors: list[list[str]] | None = None,
        player_count: int = 2,
        seat: int | None = None,
        host: bool = False,
        join: str | None = None,
        port: int = DEFAULT_PORT,
    ) -> None:
        super().__init__()
        self.messages: list[str] = []
        self._fixed_seat: int | None = None
        self._networked = False
        self._net_server: LocalWsServer | None = None
        self._cached_game: Game | None = None
        self._seen_version: int | None = None
        self.server: GameServer | None = None
        self.clients: list = []
        if join:
            self._join_remote(join, seat)
        else:
            self._bind_server(
                Game.setup(
                    player_count=player_count,
                    deal="base",
                    occupations=occupations,
                    minors=minors,
                )
            )
            if host:
                self._start_host(seat=seat if seat is not None else 0, port=port)
        self.look = theme or load_theme()
        self.pending_space: str | None = None
        self.pending_row: int | None = None
        self._pending_picks: PicksLike | None = None
        self._pending_plow_target: tuple[int, int] | None = None
        self._pending_skip: set[str] = set()
        self._pending_prefer: bool | None = None
        self._pending_effect_plow: list[tuple[int, int]] = []
        self._pending_effect_stable: list[tuple[int, int]] = []
        self._pending_occupations: list[str] = []
        self._pending_effect_major: str = ""
        self._pending_effect_minor: str = ""
        self._pending_effect_build: str = ""
        self._pending_effect_build_cell: tuple[int, int] | None = None
        self._pending_effect_bake_grain: int | None = None
        self._pending_effect_space: str = ""
        self._harvest_menu_player: int = 0
        self._menu_feed: dict[int, FeedPlan] = {}
        self._menu_craft: dict[int, CraftPlan] = {}
        self._menu_breed: dict[int, str] = {}
        self.god_actor: int = 0
        self.farm_open: bool = False
        self.trace = TraceLog(sink_path=trace_path)
        self.debug_open: bool = False
        self._last_select_line: str | None = None
        if not self.messages:
            self.messages = [
                "2 人熱座。方向鍵選格，Enter 放工人，I 看說明。滑鼠停在上方資源格看細節。按 P 準備第 1 回合。"
            ]

    def _bind_server(self, engine: Game) -> None:
        self.server = GameServer(engine)
        self.clients = [GameClient(self.server, str(index)) for index in range(len(engine.players))]
        self._cached_game = None

    def _start_host(self, *, seat: int, port: int) -> None:
        assert self.server is not None
        self._fixed_seat = seat
        self._networked = True
        self._net_server = LocalWsServer(self.server, port=port, reserved={str(seat)})
        self._net_server.start()
        count = len(self.server.engine.players)
        self.messages = [
            f"{count} 人局，你是玩家{seat + 1}（主機）。其他人執行："
            f"uv run oyster-omelette --join {self._net_server.url} --seat N"
        ]

    def _join_remote(self, url: str, seat: int | None) -> None:
        wanted = None if seat is None else str(seat)
        client = RemoteGameClient.connect(url, wanted)
        self.server = None
        self.clients = [client]
        self._fixed_seat = int(client.player_id)
        self._networked = True
        view = client.view()
        self._cached_game = view.game
        self._seen_version = view.version
        self.messages = [
            f"已加入 {url}，你是玩家{self._fixed_seat + 1}。方向鍵選格，輪到你再 Enter 放工人。"
        ]

    @property
    def game(self) -> Game:
        if self.server is not None:
            return self.server.engine
        if self._cached_game is None:
            view = self._client().view()
            self._cached_game = view.game
            self._seen_version = view.version
        assert self._cached_game is not None
        return self._cached_game

    @game.setter
    def game(self, value: Game) -> None:
        if self._net_server is not None:
            self._net_server.close()
            self._net_server = None
        self._fixed_seat = None
        self._networked = False
        self._bind_server(value)

    def _client(self):
        if self._fixed_seat is not None:
            if self.server is None:
                return self.clients[0]
            return self.clients[self._fixed_seat]
        actor = self._current_actor()
        if actor is None or actor >= len(self.clients):
            actor = 0
        return self.clients[actor]

    def _submit(self, name: str, params: dict | None = None) -> Result:
        return self._client().submit(name, params or {})

    def _visible_game(self) -> Game:
        view = self._client().view()
        if view.game is not None:
            self._cached_game = view.game
            self._seen_version = view.version
            return view.game
        return self.game

    def _intent_extras(self) -> dict:
        extras: dict = {"skip_cards": sorted(self._pending_skip)}
        if self._pending_prefer is not None:
            extras["prefer_vegetable"] = self._pending_prefer
        if self._pending_effect_plow:
            extras["plow_cells"] = [list(cell) for cell in self._pending_effect_plow]
        if self._pending_effect_stable:
            extras["stable_cells"] = [list(cell) for cell in self._pending_effect_stable]
        if self._pending_occupations:
            extras["occupations"] = list(self._pending_occupations)
        if self._pending_effect_major:
            extras["effect_major"] = self._pending_effect_major
        if self._pending_effect_minor:
            extras["effect_minor"] = self._pending_effect_minor
        if self._pending_effect_build:
            extras["effect_build"] = self._pending_effect_build
        if self._pending_effect_build_cell is not None:
            extras["effect_build_cell"] = list(self._pending_effect_build_cell)
        if self._pending_effect_bake_grain is not None:
            extras["effect_bake_grain"] = self._pending_effect_bake_grain
        if self._pending_effect_space:
            extras["effect_space"] = self._pending_effect_space
        return extras

    def _clear_intent_extras(self) -> None:
        self._pending_skip.clear()
        self._pending_prefer = None
        self._pending_effect_plow = []
        self._pending_effect_stable = []
        self._pending_occupations = []
        self._pending_effect_major = ""
        self._pending_effect_minor = ""
        self._pending_effect_build = ""
        self._pending_effect_build_cell = None
        self._pending_effect_bake_grain = None
        self._pending_effect_space = ""

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(id="status")
        yield GoodsBar(id="goods")
        with Horizontal(id="main"):
            yield BoardView(id="board")
            yield Static(id="minimap")
        yield FarmGrid(id="detail")
        yield Static(id="inspect")
        with ScrollableContainer(id="debug"):
            yield Static(id="debug-text")
        yield Footer()

    def on_mount(self) -> None:
        self.refresh_view()
        if self._networked:
            self.set_interval(0.5, self._poll_remote)

    def on_unmount(self) -> None:
        if self._net_server is not None:
            self._net_server.close()
            self._net_server = None
        if self.server is None and self.clients:
            closer = getattr(self.clients[0], "close", None)
            if closer is not None:
                closer()

    def _poll_remote(self) -> None:
        if not self._networked:
            return
        view = self._client().view()
        if view.version == self._seen_version:
            return
        self._seen_version = view.version
        if view.game is not None:
            self._cached_game = view.game
        self.refresh_view()

    def note(self, text: str) -> None:
        self.messages.append(text)
        self.messages = self.messages[-3:]
        self.trace.add("note", text)
        self.refresh_view()

    async def run_action(
        self,
        action: str | ActionParseResult,
        default_namespace: DOMNode | None = None,
        namespaces: Mapping[str, DOMNode] | None = None,
    ) -> bool:
        if isinstance(action, str):
            self.trace.add("action", action_line(action, default_namespace))
        return await super().run_action(action, default_namespace, namespaces)

    def _picking_farm(self) -> bool:
        return self.pending_space is not None

    def _board(self) -> BoardView:
        return self.query_one(BoardView)

    def on_board_view_selection_changed(self) -> None:
        if self._picking_farm():
            slot = self._board().selected_slot()
            if slot.space_id != self.pending_space:
                self._clear_pending()
        self._refresh_inspect()

    def _farm(self) -> FarmGrid:
        return self.query_one(FarmGrid)

    def refresh_view(self) -> None:
        game = self._visible_game()
        turn = game.whose_turn()
        phase = "工作中" if game.work_phase else "等待準備／回家"
        who = f"玩家{turn + 1}" if turn is not None else "—"
        harvest_hint = ""
        if is_harvest_round(game.round) and not game.work_phase and not game.harvested:
            chooser = next(
                (i for i in range(len(game.players)) if i not in game.harvest_ready),
                None,
            )
            if chooser is not None:
                harvest_hint = f"　收成 玩家{chooser + 1}：R 自動／H 手動"
            else:
                harvest_hint = "　收成回合"
        god = "　上帝" if game.god_mode else ""
        self.query_one("#status", Static).update(
            f"回合 {game.round}　{phase}　輪到 {who}{harvest_hint}{god}"
        )
        self.query_one(GoodsBar).load(game, self.look)
        board = self._board()
        board.focus_spaces = not self._picking_farm()
        board.load(game, self.look, god_mode=game.god_mode)
        self.query_one("#minimap", Static).update("農場\n" + minimap_text(game, self.look))
        self._refresh_farm()
        self._refresh_inspect()
        self._refresh_debug()
        self._log_selection()

    def _refresh_farm(self) -> None:
        farm = self._farm()
        already_open = farm.has_class("shown")
        # 待選格交給 FarmScreen modal；這裡的 inline 大圖只服務「M」純看農場。
        show = self.farm_open and not self._picking_farm()
        if not show:
            farm.remove_class("shown")
            return
        farm.add_class("shown")
        turn = self.game.whose_turn()
        if self.game.god_mode:
            actor = self.god_actor
        else:
            actor = turn if turn is not None else 0
        player = self.game.players[actor]
        legal = set()
        others = []
        for index, other in enumerate(self.game.players):
            if index == actor:
                continue
            others.append(farm_text(other, f"玩家{index + 1}", None, self.look))
        mark = "（行動中）" if turn == actor else ""
        farm.show_player(
            player,
            self.look,
            legal=legal,
            title=f"玩家{actor + 1}{mark}",
            others="\n".join(others),
            picking=False,
            keep_cursor=already_open,
        )

    def _refresh_inspect(self) -> None:
        board = self._board()
        if not board.slots:
            board.load(self.game, self.look, god_mode=self.game.god_mode)
        slot = board.selected_slot()
        last = self.messages[-1] if self.messages else ""
        lines = [selection_summary(slot, self.look), f"剛才：{last}"]
        if self.game.god_mode:
            upcoming = self.game.upcoming_round_cards()
            future = " → ".join(card_zh(card, self.look) for card in upcoming[:4])
            if len(self.game.upcoming_round_cards()) > 4:
                future += " …"
            lines.append(f"即將翻開：{future or '（沒了）'}")
        self.query_one("#inspect", Static).update("\n".join(lines))

    def action_move_up(self) -> None:
        self._move("up")

    def action_move_down(self) -> None:
        self._move("down")

    def action_move_left(self) -> None:
        self._move("left")

    def action_move_right(self) -> None:
        self._move("right")

    def action_cycle_next(self) -> None:
        # Tab 走下一格；接管掉 Textual 預設把焦點跳到下一個 focusable 的行為。
        self._move("right")

    def action_cycle_prev(self) -> None:
        self._move("left")

    def _move(self, direction: str) -> None:
        if self._picking_farm():
            self._farm().move(direction)
        else:
            self._board().move(direction)
        self._refresh_inspect()
        self._log_selection()

    def _log_selection(self) -> None:
        """把目前選取的狀態寫進軌跡：誰被選中、class 與 focus 有沒有跟上。

        選中顏色由 .selected class 與 :focus 驅動，記下此刻哪些格子抓著
        .selected，才能看出「方向鍵有動、顏色卻沒更新」是選取沒對上，
        還是 class 卡在舊格子。
        """
        cartoon = self.query(".selected")
        tagged = [_selected_label(w) for w in cartoon]
        if self._picking_farm():
            row, col = self._farm().cursor
            widget = next(
                (item for item in self.query(FarmCellWidget) if (item.row, item.col) == (row, col)),
                None,
            )
            line = (
                f"select farm cell={row},{col} "
                f"chosen_class={'selected' in widget.classes if widget else None} "
                f"focus={widget and widget.has_focus} "
                f"selected={tagged}"
            )
        else:
            board = self._board()
            if not board.slots:
                return
            slot = board.selected_slot()
            widget = next(
                (
                    item
                    for item in self.query(ActionSpaceWidget)
                    if item.slot.identity == slot.identity
                ),
                None,
            )
            line = (
                f"select space={slot.space_id or slot.identity} "
                f"chosen_class={'selected' in widget.classes if widget else None} "
                f"focus={widget.has_focus if widget else None} "
                f"selected={tagged}"
            )
        if line != self._last_select_line:
            self._last_select_line = line
            self.trace.add("select", line)

    def action_inspect(self) -> None:
        slot = self._board().selected_slot()
        self.push_screen(InspectScreen(inspect_text(slot, self.look)))

    def _current_actor(self) -> int | None:
        if self._fixed_seat is not None:
            return self._fixed_seat
        if self.game.god_mode:
            return self.god_actor
        turn = self.game.whose_turn()
        if turn is not None:
            return turn
        # 工作階段以外（例如剛開局或收成後）預設看玩家 1。
        return 0 if self.game.players else None

    def action_show_occupations(self) -> None:
        actor = self._current_actor()
        if actor is None:
            self.note("目前沒有玩家可看。")
            return
        player = self.game.players[actor]
        self.push_screen(
            HandScreen(
                f"玩家{actor + 1} 職業（手牌 {len(player.occupations_hand)}・已打出"
                f" {len(player.occupations_played)}）",
                player.occupations_hand,
                self.look,
                played=player.occupations_played,
            )
        )

    def action_use_card(self) -> None:
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            turn = 0
        player = self.game.players[turn]
        options: list[tuple[str, str]] = []
        if "A071" in player.minors_played:
            options.append(("清田鏟：移 1 份作物到空田", "A071"))
        if "B104" in player.occupations_played and player.sheep >= 1:
            options.append(("夢羊人：1 羊換成豬／菜／石", "B104"))
        if not options:
            self.note("沒有可隨時發動的卡。")
            return

        def on_pick(index: int) -> None:
            card_id = options[index][1]
            if card_id == "B104":
                self._ask_b104(turn)
                return
            result = self._submit_as(turn, "use_card", {"card_id": "A071"})
            if not result.ok:
                self.note("現在不能用清田鏟。")
                return
            self.note("清田鏟把 1 份作物移到空田。")

        if len(options) == 1:
            on_pick(0)
            return
        self.push_screen(ChoiceScreen("使用哪張卡？", options, self.look, on_pick))

    def _ask_b104(self, seat: int) -> None:
        options = [
            ("換成野豬", "wild_boar"),
            ("換成蔬菜", "vegetable"),
            ("換成石頭", "stone"),
        ]

        def on_want(index: int) -> None:
            want = options[index][1]
            result = self._submit_as(seat, "use_card", {"card_id": "B104", "want": want})
            if not result.ok:
                self.note("現在不能換羊。")
                return
            self.note("夢羊人把 1 羊換掉了。")

        self.push_screen(ChoiceScreen("夢羊人：1 羊換成什麼？", options, self.look, on_want))

    def action_show_minors(self) -> None:
        actor = self._current_actor()
        if actor is None:
            self.note("目前沒有玩家可看。")
            return
        player = self.game.players[actor]
        self.push_screen(
            HandScreen(
                f"玩家{actor + 1} 次要發展（手牌 {len(player.minors_hand)}・已打出"
                f" {len(player.minors_played)}）",
                player.minors_hand,
                self.look,
                played=player.minors_played,
            )
        )

    def action_place_selected(self) -> None:
        if self._picking_farm():
            target = self._farm().selected_cell()
            space_id = self.pending_space
            self._clear_pending()
            self._offer_or_place(space_id, target)
            return
        slot = self._board().selected_slot()
        if slot.face_down:
            self.note("這張卡還沒翻開。")
            return
        if not slot.space_id:
            self.note("沒有這個行動格。")
            return
        self._begin_or_place(slot.space_id)

    def action_cancel_pending(self) -> None:
        if self.pending_space:
            self._clear_pending()
            self.note("取消選項。")

    def action_toggle_farm(self) -> None:
        self.farm_open = not self.farm_open
        if self.farm_open:
            self.note("展開農場大圖。再按 M 收合。")
        else:
            self.note("收合農場大圖。")

    def action_cycle_theme(self) -> None:
        nxt = "text" if self.look.name != "text" else "default"
        self.look = load_theme(nxt)
        self.note(f"主題改為 {self.look.name}。也可用 --theme 或 OYSTER_THEME 指定。")

    def action_toggle_debug(self) -> None:
        self.debug_open = not self.debug_open
        self.trace.paused = self.debug_open
        self._refresh_debug()

    def _refresh_debug(self) -> None:
        panel = self.query_one("#debug", ScrollableContainer)
        panel.set_class(self.debug_open, "shown")
        if not self.debug_open:
            return
        self.query_one("#debug-text", Static).update(self.trace.render())

    def action_next_actor(self) -> None:
        if self._fixed_seat is not None:
            return
        if not self.game.god_mode:
            return
        self.god_actor = (self.god_actor + 1) % len(self.game.players)
        self.note(f"上帝指定玩家{self.god_actor + 1}操作。")

    def action_toggle_god(self) -> None:
        result = self._submit("set_god_mode", {"enabled": not self.game.god_mode})
        if not result.ok:
            self.note(f"不能切換上帝模式：{result.error_code}")
            return
        if self.game.god_mode:
            self.SUB_TITLE = "農家樂（上帝模式）"
            self.god_actor = 0
            self.note("上帝模式開啟：可略過大部分檢查，並顯示未翻開的回合卡與手牌。N 換操作者。")
        else:
            self.SUB_TITLE = "農家樂（修訂版）"
            self.note("上帝模式關閉。")

    def action_prepare(self) -> None:
        self._clear_intent_extras()
        if self.game.work_phase and not self.game.god_mode:
            self.note("這回合還沒回家。")
            return
        if self.game.round >= 14 and not self.game.god_mode:
            self.note("14 回合打完了，按 S 看分數。")
            return
        pending = self._round_start_optional()
        if pending:
            self._ask_round_start_cards(pending)
            return
        self._finish_prepare()

    def _round_start_optional(self) -> list[str]:
        from oyster_omelette.effects import optional_on_round_start

        return optional_on_round_start(self.game)

    def _ask_round_start_cards(self, pending: list[str]) -> None:
        from oyster_omelette.effects import OPTIONAL_PROMPTS

        card_id = pending[0]
        rest = pending[1:]
        if card_id == "B114":
            options = [("拿小麥（預設）", False), ("拿蔬菜", True)]

            def on_crop(index: int) -> None:
                self._pending_prefer = options[index][1]
                if rest:
                    self._ask_round_start_cards(rest)
                else:
                    self._finish_prepare()

            self.push_screen(ChoiceScreen("無子女：拿小麥還是蔬菜？", options, self.look, on_crop))
            return
        question = OPTIONAL_PROMPTS.get(card_id, "發動這張卡的效果？")
        options = [("做（預設）", False), ("跳過", True)]

        def on_confirm(index: int) -> None:
            if options[index][1]:
                self._pending_skip.add(card_id)
                if rest:
                    self._ask_round_start_cards(rest)
                else:
                    self._finish_prepare()
                return
            spec = CELL_OPTIONAL.get(card_id)
            if spec:
                kind, count = spec
                self._ask_effect_cells(
                    kind,
                    count,
                    lambda: self._ask_round_start_cards(rest) if rest else self._finish_prepare(),
                )
                return
            if rest:
                self._ask_round_start_cards(rest)
            else:
                self._finish_prepare()

        self.push_screen(ChoiceScreen(question, options, self.look, on_confirm))

    def _finish_prepare(self) -> None:
        result = self._submit("prepare_round", self._intent_extras())
        self._clear_intent_extras()
        if not result.ok:
            self.note(f"還不能準備：{result.error_code}")
            return
        card = self.game.board.revealed_round_cards[-1]
        name = self.look.space_caption(card)
        self.note(f"第 {self.game.round} 回合開始，翻開{name}。")

    def action_go_home(self) -> None:
        self._clear_intent_extras()
        if self._harvest_pending() and not self.game.work_phase:
            self._declare_auto_harvest()
            return
        if not self.game.work_phase and not self.game.god_mode:
            self.note("現在不在工作階段。")
            return
        if not self.game.god_mode:
            for player in self.game.players:
                if player.unplaced_workers > 0:
                    self.note("還有工人沒放完，不能回家。")
                    return
        from oyster_omelette.effects import optional_on_return_home

        pending = optional_on_return_home(self.game)
        if pending:
            self._ask_return_home_cards(pending)
            return
        self._finish_go_home()

    def _ask_return_home_cards(self, pending: list[str]) -> None:
        from oyster_omelette.effects import OPTIONAL_PROMPTS

        card_id = pending[0]
        rest = pending[1:]
        question = OPTIONAL_PROMPTS.get(card_id, "發動這張卡的效果？")
        options = [("做（預設）", False), ("跳過", True)]

        def on_confirm(index: int) -> None:
            if options[index][1]:
                self._pending_skip.add(card_id)
                if rest:
                    self._ask_return_home_cards(rest)
                else:
                    self._finish_go_home()
                return
            if card_id == "A152":
                self._ask_a152_occupation(rest)
                return
            if card_id == "A151":
                self._ask_a151_details(rest)
                return
            if rest:
                self._ask_return_home_cards(rest)
            else:
                self._finish_go_home()

        self.push_screen(ChoiceScreen(question, options, self.look, on_confirm))

    def _ask_a152_occupation(self, rest: list[str]) -> None:
        turn = 0
        player = self.game.players[turn]
        remaining = list(player.occupations_hand)
        if len(remaining) <= 1:
            self._pending_occupations = remaining
            if rest:
                self._ask_return_home_cards(rest)
            else:
                self._finish_go_home()
            return
        items = [(card_zh(card_id, self.look), card_id) for card_id in remaining]

        def on_pick(index: int) -> None:
            self._pending_occupations = [items[index][1]]
            if rest:
                self._ask_return_home_cards(rest)
            else:
                self._finish_go_home()

        self.push_screen(CardSelectionModal("夜校生：選要打出的職業", items, self.look, on_pick))

    def _ask_a151_details(self, rest: list[str]) -> None:
        early = self.game.board.revealed_round_cards[:4]
        empty = [
            sid
            for sid in early
            if (space := self.game.space(sid)) is not None and space.occupant is None
        ]
        if len(empty) != 1:
            if rest:
                self._ask_return_home_cards(rest)
            else:
                self._finish_go_home()
            return
        space_id = empty[0]
        if space_id in {"major_or_minor", "renovation"}:
            self._ask_a151_improvement(rest)
            return
        if rest:
            self._ask_return_home_cards(rest)
        else:
            self._finish_go_home()

    def _ask_a151_improvement(self, rest: list[str]) -> None:
        from oyster_omelette.tui.card_select_view import GROUP_HEADER

        player = self.game.players[0]
        items = []
        for label, card_id, enabled in improvement_options(self.game, player, self.look):
            if card_id == GROUP_HEADER:
                items.append((label, card_id, False))
                continue
            if enabled:
                items.append((label, card_id, True))
        if not any(on for _label, card_id, on in items if card_id != GROUP_HEADER):
            if rest:
                self._ask_return_home_cards(rest)
            else:
                self._finish_go_home()
            return

        def on_confirm(index: int) -> None:
            card_id = items[index][1]
            if card_id in ALL_MAJORS:
                self._pending_effect_major = card_id
            elif card_id:
                self._pending_effect_minor = card_id
            if rest:
                self._ask_return_home_cards(rest)
            else:
                self._finish_go_home()

        self.push_screen(CardSelectionModal("吟遊人：選要蓋的發展", items, self.look, on_confirm))

    def _finish_go_home(self) -> None:
        result = self._submit("return_home", self._intent_extras())
        self._clear_intent_extras()
        if not result.ok:
            self.note("還有工人沒放完，不能回家。")
            return
        if is_harvest_round(self.game.round):
            self._prompt_harvest_choice()
        else:
            self.note("農夫回家了。")

    def action_harvest_menu(self) -> None:
        self._clear_intent_extras()
        if self.game.work_phase and not self.game.god_mode:
            self.note("先回家再收成。")
            return
        if not is_harvest_round(self.game.round) and not self.game.god_mode:
            self.note("這一回合沒有收成。")
            return
        if self.game.harvested and not self.game.god_mode:
            self.note("這一回合已經收成過了。")
            return
        if not self._can_choose_harvest():
            chooser = self._harvest_chooser()
            if chooser is not None:
                self.note(f"等玩家{chooser + 1} 選收成（R 自動／H 手動）。")
            return
        chooser = self._harvest_chooser()
        assert chooser is not None
        self._harvest_menu_player = chooser
        self._ask_feed_plan()

    def _harvest_pending(self) -> bool:
        game = self.game
        return bool(is_harvest_round(game.round) and not game.work_phase and not game.harvested)

    def _harvest_chooser(self) -> int | None:
        for index in range(len(self.game.players)):
            if index not in self.game.harvest_ready:
                return index
        return None

    def _can_choose_harvest(self) -> bool:
        chooser = self._harvest_chooser()
        if chooser is None:
            return False
        if self._fixed_seat is None:
            return True
        return chooser == self._fixed_seat

    def _prompt_harvest_choice(self) -> None:
        chooser = self._harvest_chooser()
        if chooser is None:
            return
        self.note(f"收成：玩家{chooser + 1} 按 R 自動／H 手動。")

    def _declare_auto_harvest(self) -> None:
        if not self._can_choose_harvest():
            chooser = self._harvest_chooser()
            if chooser is not None:
                self.note(f"等玩家{chooser + 1} 選收成（R 自動／H 手動）。")
            return
        chooser = self._harvest_chooser()
        if chooser is None:
            return
        self._commit_harvest_choice(chooser)

    def _choice_params(self, seat: int) -> dict:
        params: dict = {}
        feed = self._menu_feed.get(seat)
        if feed is not None:
            params["feed_plan"] = asdict(feed)
        craft = self._menu_craft.get(seat)
        if craft is not None:
            params["craft_plan"] = asdict(craft)
        breed = self._menu_breed.get(seat)
        if breed is not None:
            params["breed_prefer"] = breed
        params.update(self._intent_extras())
        return params

    def _submit_as(self, seat: int, name: str, params: dict | None = None) -> Result:
        if self._fixed_seat is not None:
            return self._client().submit(name, params or {})
        if seat >= len(self.clients):
            return self._client().submit(name, params or {})
        return self.clients[seat].submit(name, params or {})

    def _commit_harvest_choice(self, seat: int) -> None:
        last = all(
            index == seat or index in self.game.harvest_ready
            for index in range(len(self.game.players))
        )
        if last:
            self._harvest_menu_player = seat
            self._run_harvest()
            return
        result = self._submit_as(seat, "harvest_choice", self._choice_params(seat))
        if not result.ok:
            self.note(f"還不能收成：{result.error_code}")
            return
        self._prompt_harvest_choice()

    def _ask_feed_plan(self) -> None:
        index = self._harvest_menu_player
        options: list[tuple[str, object]] = [
            ("自動吃飯", None),
            (
                "不把小麥蔬菜動物換成食物",
                FeedPlan(grain=0, vegetable=0, sheep=0, wild_boar=0, cattle=0),
            ),
            ("留著小麥蔬菜，動物可煮", FeedPlan(grain=0, vegetable=0)),
            ("留著動物不煮", FeedPlan(sheep=0, wild_boar=0, cattle=0)),
            ("逐項指定用掉的小麥／蔬菜／動物", CUSTOM_FEED),
        ]
        title = f"玩家{index + 1} 餵食"

        def on_confirm(i: int) -> None:
            plan = options[i][1]
            if plan is CUSTOM_FEED:
                self._ask_feed_counts({})
                return
            if plan is not None:
                self._menu_feed[index] = plan
            self._ask_craft_plan()

        def on_cancel() -> None:
            self._commit_harvest_choice(index)

        self.push_screen(ChoiceScreen(title, options, self.look, on_confirm, on_cancel))

    def _ask_feed_counts(self, values: dict[str, int], step: int = 0) -> None:
        """逐項問要用掉幾顆小麥、蔬菜、幾隻動物。沒有的資源跳過。"""
        from oyster_omelette.majors import can_cook

        player = self.game.players[self._harvest_menu_player]
        cook = can_cook(player)
        while step < len(_FEED_COUNT_STEPS):
            kind, label = _FEED_COUNT_STEPS[step]
            have = getattr(player, kind)
            if kind in {"sheep", "wild_boar", "cattle"} and not cook:
                values[kind] = 0
                step += 1
                continue
            if have <= 0:
                values[kind] = 0
                step += 1
                continue
            options = feed_count_options(label, have)
            title = f"玩家{self._harvest_menu_player + 1} 餵食：用幾{label}？"

            def on_confirm(i: int, step=step, kind=kind, options=options) -> None:
                values[kind] = options[i][1]
                self._ask_feed_counts(values, step + 1)

            def on_cancel() -> None:
                self._commit_harvest_choice(self._harvest_menu_player)

            self.push_screen(ChoiceScreen(title, options, self.look, on_confirm, on_cancel))
            return
        self._menu_feed[self._harvest_menu_player] = FeedPlan(
            grain=values.get("grain", 0),
            vegetable=values.get("vegetable", 0),
            sheep=values.get("sheep", 0),
            wild_boar=values.get("wild_boar", 0),
            cattle=values.get("cattle", 0),
        )
        self._ask_craft_plan()

    def _ask_craft_plan(self) -> None:
        player = self.game.players[self._harvest_menu_player]
        names = {"joinery": "木工坊", "pottery": "陶藝坊", "basketmaker": "籃匠工坊"}
        owned = [m for m in ("joinery", "pottery", "basketmaker") if m in player.majors]
        if not owned:
            self._ask_breed_plan()
            return
        options: list[tuple[str, object]] = [("工坊都換", None)]
        for major_id in owned:
            options.append((f"{names[major_id]}不換", CraftPlan(**{major_id: False})))
        options.append(("工坊都不換", CraftPlan(joinery=False, pottery=False, basketmaker=False)))
        title = f"玩家{self._harvest_menu_player + 1} 工坊換食"

        def on_confirm(i: int) -> None:
            plan = options[i][1]
            if plan is not None:
                self._menu_craft[self._harvest_menu_player] = plan
            self._ask_breed_plan()

        def on_cancel() -> None:
            self._commit_harvest_choice(self._harvest_menu_player)

        self.push_screen(ChoiceScreen(title, options, self.look, on_confirm, on_cancel))

    def _ask_breed_plan(self) -> None:
        from oyster_omelette.animals import animal_total
        from oyster_omelette.pastures import capacity_for

        player = self.game.players[self._harvest_menu_player]
        ready = [kind for kind in ("sheep", "wild_boar", "cattle") if getattr(player, kind) >= 2]
        if not ready or animal_total(player) >= capacity_for(player):
            self._commit_harvest_choice(self._harvest_menu_player)
            return
        options: list[tuple[str, object]] = [
            ("羊→豬→牛", None),
            ("野豬先繁殖", "wild_boar"),
            ("牛先繁殖", "cattle"),
        ]
        title = f"玩家{self._harvest_menu_player + 1} 繁殖順序"

        def on_confirm(i: int) -> None:
            prefer = options[i][1]
            if prefer is not None:
                self._menu_breed[self._harvest_menu_player] = str(prefer)
            self._commit_harvest_choice(self._harvest_menu_player)

        def on_cancel() -> None:
            self._commit_harvest_choice(self._harvest_menu_player)

        self.push_screen(ChoiceScreen(title, options, self.look, on_confirm, on_cancel))

    def _run_harvest(self) -> None:
        if self.game.harvested and not self.game.god_mode:
            self.note("這一回合已經收成過了。")
            return
        from oyster_omelette.effects import optional_on_harvest

        pending = optional_on_harvest(self.game)
        if pending:
            self._ask_harvest_cards(pending)
            return
        self._finish_harvest()

    def _ask_harvest_cards(self, pending: list[str]) -> None:
        from oyster_omelette.effects import OPTIONAL_PROMPTS

        card_id = pending[0]
        rest = pending[1:]
        question = OPTIONAL_PROMPTS.get(card_id, "發動這張卡的效果？")
        options = [("做（預設）", False), ("跳過", True)]

        def on_confirm(index: int) -> None:
            if options[index][1]:
                self._pending_skip.add(card_id)
            if rest:
                self._ask_harvest_cards(rest)
            else:
                self._finish_harvest()

        self.push_screen(ChoiceScreen(question, options, self.look, on_confirm))

    def _finish_harvest(self) -> None:
        if self.game.harvested and not self.game.god_mode:
            self.note("這一回合已經收成過了。")
            return
        before = [player.begging for player in self.game.players]
        seat = self._harvest_chooser()
        if seat is None:
            return
        result = self._submit_as(seat, "harvest_choice", self._choice_params(seat))
        self._clear_intent_extras()
        self._menu_feed = {}
        self._menu_craft = {}
        self._menu_breed = {}
        if not result.ok:
            self.note(f"還不能收成：{result.error_code}")
            return
        bits = []
        for index, player in enumerate(self.game.players):
            gained = player.begging - before[index]
            if gained:
                bits.append(f"玩家{index + 1}乞討{gained}")
        if bits:
            self.note("農夫回家並收成：" + "，".join(bits))
        else:
            self.note("農夫回家並收成，兩家都吃飽了。")
        if self.game.is_finished():
            self.note("第 14 回合結束。")
        self.push_screen(HarvestSummaryScreen(self.game), self._after_harvest_summary)

    def action_help(self) -> None:
        self.note(
            "方向鍵／Tab 選格。Enter／空白放工人。I 跳出格子說明。"
            "C 職業手牌  J 主要發展  V 次要發展  U 隨時卡。"
            "P 準備  R 回家（收成時再按是自動）  H 手動收成  S 計分  G 上帝  N 換操作者  M 農場  T 主題  ? 按鍵  Q 離開。"
            "犁田建造柵欄蓋房先選行動再方向鍵選農場格。"
            "技能培訓／發展技術／糧食生產會先列出選項，Enter 用預設。"
        )

    def action_toggle_game_log(self) -> None:
        if isinstance(self.screen, GameLogScreen):
            self.pop_screen()
        else:
            self.push_screen(GameLogScreen(self.game.log))

    def _after_harvest_summary(self, _result=None) -> None:
        if self.game.is_finished():
            self._push_final_score()

    def _push_final_score(self) -> None:
        if isinstance(self.screen, ScoreScreen):
            return
        self.push_screen(ScoreScreen(self.game, final=True))

    def action_show_score(self) -> None:
        self.push_screen(ScoreScreen(self.game, final=self.game.is_finished()))

    def action_show_supply(self) -> None:
        self.push_screen(SupplyScreen(self.game, self.look))

    def on_key(self, event) -> None:
        self.trace.add("key", key_line(event.key, event.character, self.focused))
        if not event.character:
            return
        if self.pending_space:
            if event.character in "012345":
                self._pick_cell_digit(event.character)
                event.stop()
            return
        if event.character in SPACE_KEYS and event.character not in RESERVED_KEYS:
            self.place_by_key(event.character)
            event.stop()

    def _clear_pending(self) -> None:
        self.pending_space = None
        self.pending_row = None
        self._pending_picks = None
        self._pending_plow_target = None

    def _pick_cell_digit(self, key: str) -> None:
        if key == "0":
            self._clear_pending()
            self.note("取消選格。")
            return
        if self.pending_row is None:
            if key in "123":
                self.pending_row = int(key) - 1
                self.note(f"第 {key} 列，再按行 1-5。或改用方向鍵後 Enter。")
            return
        if key in "12345":
            target = (self.pending_row, int(key) - 1)
            space_id = self.pending_space
            self._clear_pending()
            self._offer_or_place(space_id, target)
            return

    def place_by_key(self, key: str) -> None:
        if key not in SPACE_KEYS:
            return
        index = SPACE_KEYS.index(key)
        slots = board_slots(self.game, god_mode=self.game.god_mode)
        revealed = [slot for slot in slots if not slot.face_down]
        if index >= len(revealed):
            self.note("沒有這個按鍵對應的格子。")
            return
        space_id = revealed[index].space_id
        if not space_id:
            self.note("沒有這個按鍵對應的格子。")
            return
        self._begin_or_place(space_id)

    def _begin_or_place(self, space_id: str) -> None:
        if space_id == "day_laborer":
            self._push_day_laborer_plow()
            return
        if space_id == "farm_expansion":
            self._ask_expand_kind(space_id)
            return
        if space_id in NEEDS_CELL:
            self.pending_space = space_id
            self.pending_row = None
            self._push_farm_screen(space_id)
            return
        self._offer_or_place(space_id, None)

    def _push_day_laborer_plow(self) -> None:
        """有耕地助手（B091）時，放日工先選要犁的田；沒有就直接放。"""
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self.note("沒有人可以放了，按 R 回家。")
            return
        player = self.game.players[turn]
        legal = plow_choice_cells(player)
        if not legal:
            self._offer_or_place("day_laborer", None)
            return
        options = [("選要犁的田（預設）", True), ("不犁，只拿日工食", False)]

        def on_kind(index: int) -> None:
            if not options[index][1]:
                self._place_on("day_laborer", None, FieldPicks(plow=False))
                return

            def on_confirm(cell: object) -> None:
                assert isinstance(cell, tuple)
                self._place_on("day_laborer", None, FieldPicks(plow_cell=cell))

            def on_cancel() -> None:
                self.note("取消選格。")

            self.push_screen(
                FarmScreen(
                    player,
                    self.look,
                    legal=legal,
                    title="選耕地助手要犁的田",
                    on_confirm=on_confirm,
                    on_cancel=on_cancel,
                )
            )

        self.push_screen(ChoiceScreen("耕地助手：要犁田嗎？", options, self.look, on_kind))
        self.note("可犁田或只拿日工食。Esc 取消選格。")

    def _push_farm_screen(self, space_id: str) -> None:
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self.note("沒有人可以放了，按 R 回家。")
            self._clear_pending()
            return
        player = self.game.players[turn]
        legal = legal_cells_for(player, space_id)
        caption = self.look.space_caption(space_id)
        multi = space_id == "fences"

        def on_confirm(result: object) -> None:
            self._clear_pending()
            if multi:
                cells = result if isinstance(result, set) else {result}
                self._place_on(space_id, None, None, cells=cells)
            else:
                assert isinstance(result, tuple)
                self._after_cell_choice(space_id, result)

        def on_cancel() -> None:
            self._clear_pending()
            self.note("取消選格。")

        hint = "方向鍵選格後 Enter，Esc／0 取消。"
        if multi:
            hint = "方向鍵選格，空白標記多格圍成一塊，Enter 確認，Esc／0 取消。"
        self.push_screen(
            FarmScreen(
                player,
                self.look,
                legal=legal,
                title=f"選{caption}的格子",
                multi=multi,
                on_confirm=on_confirm,
                on_cancel=on_cancel,
            )
        )
        self.note(f"選{caption}的格子：{hint}")

    def _after_cell_choice(self, space_id: str, target: tuple[int, int]) -> None:
        """其他要選格的行動選好後直接結算；擴建已改走 _ask_expand_kind。"""
        self._offer_or_place(space_id, target)

    def _expand_player(self):
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            return None
        return self.game.players[turn]

    def _ask_expand_kind(self, space_id: str) -> None:
        """擴建先決定要蓋房還是馬廄，不夠材也不會被引擎偷偷改蓋另一種。"""
        player = self._expand_player()
        if player is None:
            self.note("沒有人可以放了，按 R 回家。")
            return
        from oyster_omelette.effects import can_afford_room
        from oyster_omelette.farmyard import first_legal_room, first_legal_stable

        can_room = can_afford_room(player) and first_legal_room(player.farm) is not None
        can_stable = player.wood >= 2 and first_legal_stable(player.farm) is not None
        if not can_room and not can_stable:
            self.note("木頭和材料都不夠，這次什麼也蓋不了。")
            return
        options: list[tuple[str, ExpandPicks]] = []
        if can_room:
            options.append(("只蓋 1 間房", ExpandPicks(rooms=True, stables=False)))
            options.append(
                (
                    "標記多間房（空白鍵）",
                    ExpandPicks(rooms=True, stables=False, continue_expand=False),
                )
            )
            options.append(
                ("連蓋房到材料用完", ExpandPicks(rooms=True, stables=False, continue_expand=True))
            )
        if can_room and can_stable:
            options.append(("房＋馬廄", ExpandPicks(rooms=True, stables=True)))
        if can_stable:
            options.append(("馬廄（空白鍵多選格）", ExpandPicks(rooms=False, stables=True)))

        def on_confirm(index: int) -> None:
            label, plan = options[index]
            if "標記多間房" in label:
                self._ask_room_marks(space_id, plan)
            else:
                self._run_expand_plan(space_id, plan)

        def on_cancel() -> None:
            self._clear_pending()
            self.note("取消擴建。")

        self.push_screen(ChoiceScreen("擴建農場：要蓋什麼？", options, self.look, on_confirm))
        self.note("先決定蓋房或馬廄；每間馬廄 2 木，可用空白鍵一次標好幾格。")

    def _stable_spots(self, player) -> set[tuple[int, int]]:
        from oyster_omelette.farmyard import CellKind

        return {
            (row, col)
            for row in range(player.farm.rows)
            for col in range(player.farm.cols)
            if player.farm.cell(row, col).kind == CellKind.EMPTY
            and not player.farm.cell(row, col).stable
        }

    def _run_expand_plan(self, space_id: str, plan: ExpandPicks) -> None:
        """依方案進入選格：有房先挑房間格，接著（若有）標記馬廄位置。"""
        player = self._expand_player()
        if player is None:
            self._clear_pending()
            return
        from oyster_omelette.farmyard import can_place_room

        if plan.rooms:
            spots = {
                (row, col)
                for row in range(player.farm.rows)
                for col in range(player.farm.cols)
                if can_place_room(player.farm, row, col)
            }

            def on_room(cell: object) -> None:
                assert isinstance(cell, tuple)
                if plan.stables:
                    self._ask_stable_marks(space_id, plan, cell)
                else:
                    self._place_on(space_id, cell, plan)

            def on_cancel() -> None:
                self._clear_pending()
                self.note("取消擴建。")

            self.push_screen(
                FarmScreen(
                    player,
                    self.look,
                    legal=spots,
                    title="選要蓋的房間格",
                    on_confirm=on_room,
                    on_cancel=on_cancel,
                )
            )
            self.note("方向鍵選房間格後 Enter，Esc 取消。")
        elif plan.stables:
            self._ask_stable_marks(space_id, plan, None)

    def _ask_room_marks(self, space_id: str, plan: ExpandPicks) -> None:
        """空白鍵標記要蓋的房間格；Enter 一次蓋完標記的。"""
        player = self._expand_player()
        if player is None:
            self._clear_pending()
            return
        spots = self._stable_spots(player)

        def on_confirm(cells: object) -> None:
            if isinstance(cells, tuple):
                cells = {cells}
            assert isinstance(cells, set)
            self._place_on(space_id, None, plan, cells=set(cells))

        def on_cancel() -> None:
            self._clear_pending()
            self.note("取消擴建。")

        if not spots:
            self._place_on(space_id, None, plan)
            return
        self.push_screen(
            FarmScreen(
                player,
                self.look,
                legal=spots,
                multi=True,
                title="用空白鍵標記要蓋的房間",
                on_confirm=on_confirm,
                on_cancel=on_cancel,
            )
        )
        self.note("方向鍵移動、空白鍵標記／取消、Enter 確認。")

    def _ask_stable_marks(
        self,
        space_id: str,
        plan: ExpandPicks,
        room_target: tuple[int, int] | None,
    ) -> None:
        player = self._expand_player()
        if player is None:
            self._clear_pending()
            return
        spots = self._stable_spots(player)

        def on_confirm(cells: object) -> None:
            assert isinstance(cells, set)
            self._place_on(space_id, room_target, plan, cells=set(cells))

        def on_cancel() -> None:
            self._clear_pending()
            self.note("取消擴建。")

        if not spots:
            # 沒地方放馬廄就直接結算（只有房 or 材料用不到馬廄格）。
            self._place_on(space_id, room_target, plan)
            return
        self.push_screen(
            FarmScreen(
                player,
                self.look,
                legal=spots,
                multi=True,
                title="用空白鍵標記每間馬廄的位置",
                on_confirm=on_confirm,
                on_cancel=on_cancel,
            )
        )
        self.note("方向鍵移動、空白鍵標記／取消、Enter 確認；每間 2 木。")

    def _offer_or_place(self, space_id: str | None, target: tuple[int, int] | None) -> None:
        if not space_id:
            return
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self.note("沒有人可以放了，按 R 回家。")
            return
        player = self.game.players[turn]
        if space_id in {"lessons", "lessons_3p", "lessons_4p"}:
            self._offer_occupation(space_id, target, player)
            return
        if space_id in {
            "meeting_place",
            "family_growth",
            "family_growth_without_room",
            "major_or_minor",
            "renovation",
        }:
            self._offer_card(space_id, target, player)
            return
        if space_id in {"sheep", "wild_boar", "cattle"}:
            self._offer_cook_choice(space_id, target, player)
            return
        options = space_options(self.game, player, space_id)
        if space_id in {"sow_and_or_bake", "plow_and_or_sow"} and len(options) > 1:
            title = f"{self.look.space_caption(space_id)}：選一個做法"

            def on_sow_choice(
                index: int, space_id=space_id, target=target, options=options
            ) -> None:
                picks = options[index][1]
                if picks.sow:
                    self._push_sow_field_screen(space_id, target, picks)
                else:
                    self._ask_bake_then_place(space_id, target, picks)

            self.app.push_screen(ChoiceScreen(title, options, self.look, on_sow_choice))
            return
        if len(options) > 1:
            title = f"{self.look.space_caption(space_id)}：選一個做法"

            def on_confirm(index: int, space_id=space_id, target=target, options=options) -> None:
                picks = options[index][1]
                self._place_on(space_id, target, picks)

            self.push_screen(ChoiceScreen(title, options, self.look, on_confirm))
            return
        picks = options[0][1] if options else None
        self._place_on(space_id, target, picks)

    def _planned_sow_plants(self) -> list[tuple[int, int, str]]:
        picks = self._pending_picks
        if isinstance(picks, FieldPicks) and picks.sow_plants:
            return list(picks.sow_plants)
        return []

    def _plow_sow_extra(
        self, space_id: str, target: tuple[int, int] | None, picks: FieldPicks
    ) -> set[tuple[int, int]]:
        """耕且播時，這回合剛選來犁、現在還是空地的那格也可以播。"""
        if space_id == "plow_and_or_sow" and picks.plow and target is not None:
            return {target}
        return set()

    def _can_sow_more(
        self,
        player,
        plants: list[tuple[int, int, str]],
        extra: set[tuple[int, int]] | None = None,
    ) -> bool:
        taken = {(row, col) for row, col, _crop in plants}
        if not legal_sow_cells(player, taken, extra=extra):
            return False
        used_grain = sum(1 for _r, _c, crop in plants if crop == "grain")
        used_veg = sum(1 for _r, _c, crop in plants if crop == "vegetable")
        return player.grain - used_grain > 0 or player.vegetable - used_veg > 0

    def _push_sow_field_screen(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: FieldPicks,
    ) -> None:
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self.note("沒有人可以放，按 R 回家。")
            return
        player = self.game.players[turn]
        self._pending_picks = picks
        self._pending_plow_target = target
        taken = {(row, col) for row, col, _crop in self._planned_sow_plants()}
        extra = self._plow_sow_extra(space_id, target, picks)
        legal = legal_sow_cells(player, taken, extra=extra)
        if not legal:
            if self._planned_sow_plants():
                self._finish_sow_picks(space_id, target, picks)
                return
            self.note("沒有空田可播。")
            return
        caption = self.look.space_caption(space_id)
        already = bool(taken)

        def on_confirm(cell: tuple[int, int]) -> None:
            self._push_crop_screen(space_id, cell)

        def on_cancel() -> None:
            pending = self._pending_picks
            plow_target = self._pending_plow_target
            planted = isinstance(pending, FieldPicks) and pending.sow_plants
            if planted:
                self._finish_sow_picks(space_id, plow_target, pending)
                return
            self._clear_pending()
            self.note("取消選格。")

        self.app.push_screen(
            FarmScreen(
                player,
                self.look,
                legal=legal,
                title=f"選{caption}要播的田",
                on_confirm=on_confirm,
                on_cancel=on_cancel,
            )
        )
        if already:
            self.note("還有空田。選下一塊要播的田，Esc 結束播種。")
        else:
            self.note(f"選{caption}要播的田：方向鍵選格後 Enter，Esc／0 取消。")

    def _finish_sow_picks(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: FieldPicks,
    ) -> None:
        self._clear_pending()
        self._ask_bake_then_place(space_id, target, picks)

    def _push_crop_screen(self, space_id: str, cell: tuple[int, int]) -> None:
        """選好田後，彈出作物選單（只列手頭還有的種子），確認後可再播下一塊。"""
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self._clear_pending()
            return
        player = self.game.players[turn]
        row, col = cell
        planned = self._planned_sow_plants()
        used_grain = sum(1 for _r, _c, crop in planned if crop == "grain")
        used_veg = sum(1 for _r, _c, crop in planned if crop == "vegetable")
        options: list[tuple[str, FieldPicks]] = []
        if player.grain - used_grain > 0:
            options.append(("播小麥", FieldPicks(sow_plants=[(row, col, "grain")])))
        if player.vegetable - used_veg > 0:
            options.append(("播蔬菜", FieldPicks(sow_plants=[(row, col, "vegetable")])))
        if not options:
            pending = self._pending_picks
            if isinstance(pending, FieldPicks) and pending.sow_plants:
                self._finish_sow_picks(space_id, self._pending_plow_target, pending)
                return
            self._clear_pending()
            self.note("沒有種子可播。")
            return

        def on_confirm(index: int, space_id=space_id, options=options) -> None:
            base = self._pending_picks
            plow_target = self._pending_plow_target
            extra = options[index][1].sow_plants or []
            if not isinstance(base, FieldPicks):
                self._clear_pending()
                return
            plants = list(base.sow_plants or []) + list(extra)
            merged = merge_picks(base, FieldPicks(sow_plants=plants))
            assert isinstance(merged, FieldPicks)
            upcoming = self._plow_sow_extra(space_id, plow_target, merged)
            if self._can_sow_more(player, plants, extra=upcoming):
                self._push_sow_field_screen(space_id, plow_target, merged)
                return
            self._finish_sow_picks(space_id, plow_target, merged)

        self.app.push_screen(ChoiceScreen("種什麼作物？", options, self.look, on_confirm))
        self.note("方向鍵切作物，Enter 確認，Esc 取消。")

    def _offer_cook_choice(self, space_id: str, target: tuple[int, int] | None, player) -> None:
        """拿動物住不下且有爐時，先問住不下的要煮幾隻；其餘直接放。"""
        from oyster_omelette.animals import remaining_for
        from oyster_omelette.majors import can_cook

        space = self.game.space(space_id)
        amount = space.accumulated if space else 0
        extra = amount - remaining_for(player, space_id)
        if extra <= 0 or not can_cook(player):
            self._ask_animal_place(space_id, target, player, None)
            return
        options: list[tuple[str, object]] = [
            ("全煮（自動）", None),
            *(
                (
                    f"只煮 {count} 隻",
                    CookPicks(cook_animals=count),
                )
                for count in range(1, extra)
            ),
            ("都不煮，讓牠們跑", CookPicks(cook_animals=0)),
        ]
        title = f"{self.look.space_caption(space_id)}：住不下 {extra} 隻"

        def on_confirm(index: int) -> None:
            self._ask_animal_place(space_id, target, player, options[index][1])

        self.push_screen(ChoiceScreen(title, options, self.look, on_confirm))

    def _ask_animal_place(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        player,
        picks: CookPicks | None,
    ) -> None:
        """多塊牧場／畜舍時可指定新動物關在哪一格；只有一個住處就自動排。"""
        from oyster_omelette.animals import housing_choice_needed, legal_animal_cells, remaining_for

        room = remaining_for(player, space_id)
        spots = legal_animal_cells(player, space_id)
        if room <= 0 or not housing_choice_needed(player):
            self._place_on(space_id, target, picks)
            return

        def on_confirm(cell: object) -> None:
            assert isinstance(cell, tuple)
            base = picks if picks is not None else CookPicks()
            self._place_on(
                space_id, target, CookPicks(cook_animals=base.cook_animals, place_cell=cell)
            )

        def on_cancel() -> None:
            self._place_on(space_id, target, picks)

        self.push_screen(
            FarmScreen(
                player,
                self.look,
                legal=spots,
                title="選要把動物關在哪一格",
                on_confirm=on_confirm,
                on_cancel=on_cancel,
            )
        )
        self.note("方向鍵選牧場／畜舍／房間後 Enter；Esc 用自動排法。")

    def _ask_oven_bake(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: CardPicks,
    ) -> None:
        """蓋黏土爐／石爐且手上有小麥時，先問烤幾顆。"""
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        player = self.game.players[turn] if turn is not None else None
        count = 0 if player is None else player.grain
        options: list[tuple[str, CardPicks]] = [
            (f"烤光 {count} 顆", CardPicks(major=picks.major, minor="", bake_grain=None))
        ]
        for grains in range(1, count):
            options.append(
                (
                    f"只烤 {grains} 顆",
                    CardPicks(major=picks.major, minor="", bake_grain=grains),
                )
            )
        options.append(("不烤", CardPicks(major=picks.major, minor="", bake_grain=0)))
        title = f"{self.look.space_caption(space_id)}：蓋爐後烤幾顆小麥？"

        def on_confirm(index: int, space_id=space_id, target=target, options=options) -> None:
            self._place_on(space_id, target, options[index][1])

        self.push_screen(ChoiceScreen(title, options, self.look, on_confirm))

    def _ask_bake_then_place(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: FieldPicks,
    ) -> None:
        """做法含烤麵包且有「不會種掉的小麥」時，先問烤幾顆再放工人；其餘直接放。"""
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        player = self.game.players[turn] if turn is not None else None
        bakeable = 0 if player is None else self._bakeable_grain(player, picks)
        if picks.bake and bakeable > 0:
            options = bake_grain_options(bakeable)
            title = f"{self.look.space_caption(space_id)}：烤幾顆小麥？"

            def on_confirm(
                index: int, space_id=space_id, target=target, picks=picks, options=options
            ) -> None:
                self._place_on(space_id, target, merge_picks(picks, options[index][1]))

            self.push_screen(ChoiceScreen(title, options, self.look, on_confirm))
            return
        self._place_on(space_id, target, picks)

    def _bakeable_grain(self, player, picks: FieldPicks) -> int:
        """烤麵包可用的小麥：手上小麥扣掉準備種到田裡的小麥。"""
        reserved = 0
        for plant in picks.sow_plants or []:
            if len(plant) == 3 and plant[2] == "grain":
                reserved += 1
        return max(0, player.grain - reserved)

    def _offer_occupation(self, space_id: str, target: tuple[int, int] | None, player) -> None:
        items = occupation_options(self.game, player, space_id, self.look)
        if not items:
            self.note("沒有職業手牌可打。")
            return

        def on_confirm(index: int, space_id=space_id, target=target, items=items) -> None:
            self._place_on(space_id, target, CardPicks(occupation=items[index][1]))

        self.app.push_screen(CardSelectionModal("選職業卡", items, self.look, on_confirm))
        self.note("職業手牌：方向鍵選卡後 Enter。灰階表示費用或前提不足。Esc 取消。")

    def _offer_card(self, space_id: str, target: tuple[int, int] | None, player) -> None:
        """主發／次發的選卡：全部列出，條件不符的灰階不可選。"""
        if space_id in {"major_or_minor", "renovation"}:
            items = improvement_options(self.game, player, self.look, space_id=space_id)
        else:
            items = minor_options(self.game, player, self.look)
        title = f"{self.look.space_caption(space_id)}：選一張卡"

        def on_confirm(index: int, space_id=space_id, target=target, items=items) -> None:
            label, card_id, _enabled = items[index]
            if card_id in ALL_MAJORS:
                picks = CardPicks(major=card_id, minor="")
            elif card_id:
                picks = CardPicks(major="", minor=card_id)
            else:
                picks = CardPicks(major="", minor="")
            if card_id and card_id.startswith("hearth") and owns(player, "fireplace"):
                self._ask_hearth_pay(space_id, target, picks)
                return
            if card_id in PLAY_PLOW_CARDS:
                self._ask_play_plow(space_id, target, picks)
                return
            if card_id in PLAY_STABLE_CARDS:
                self._ask_play_stable(space_id, target, picks)
                return
            if card_id in {"clay_oven", "stone_oven"} and player.grain > 0:
                self._ask_oven_bake(space_id, target, picks)
                return
            if card_id and card_id not in ALL_MAJORS:
                from oyster_omelette.cards import minor_pay_choices

                choices = minor_pay_choices(player, card_id)
                if choices:
                    self._ask_minor_pay(space_id, target, picks, choices)
                    return
            self._place_on(space_id, target, picks)

        self.app.push_screen(CardSelectionModal(title, items, self.look, on_confirm))
        self.note(f"{title}。灰階表示費用或前提不足。")

    def _ask_play_plow(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: CardPicks,
        remaining: int | None = None,
        chosen: list[tuple[int, int]] | None = None,
    ) -> None:
        """打出立刻犁田：先選格再放工人。A020 可選至多 2 塊。"""
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self._place_on(space_id, target, picks)
            return
        player = self.game.players[turn]
        if remaining is None:
            remaining = 2 if picks.minor == "A020" else 1
        chosen = list(chosen or [])
        legal = legal_plow_cells(player, set(chosen))
        if not legal:
            if chosen:
                self._place_on(
                    space_id,
                    target,
                    CardPicks(minor=picks.minor, plow_cells=chosen, plow_cell=chosen[0]),
                )
            else:
                self._place_on(space_id, target, picks)
            return

        def on_confirm(cell: object) -> None:
            assert isinstance(cell, tuple)
            picked = chosen + [cell]
            if remaining > 1:
                self._ask_play_plow(space_id, target, picks, remaining - 1, picked)
                return
            extra = {"plow_cell": picked[0], "plow_cells": picked if len(picked) > 1 else None}
            self._place_on(space_id, target, CardPicks(minor=picks.minor, **extra))

        def on_cancel() -> None:
            if chosen:
                extra = {"plow_cell": chosen[0], "plow_cells": chosen if len(chosen) > 1 else None}
                self._place_on(space_id, target, CardPicks(minor=picks.minor, **extra))
                return
            self.note("取消選格。")

        self.push_screen(
            FarmScreen(
                player,
                self.look,
                legal=legal,
                title="選要犁的田",
                on_confirm=on_confirm,
                on_cancel=on_cancel,
            )
        )
        more = "還可再選。Esc 停在已選的格。" if remaining > 1 else "Esc 取消。"
        self.note(f"選要犁的田：方向鍵選格後 Enter。{more}")

    def _ask_play_stable(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: CardPicks,
    ) -> None:
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self._place_on(space_id, target, picks)
            return
        player = self.game.players[turn]
        legal = legal_a001_stable_cells(player)
        if not legal:
            self._place_on(space_id, target, picks)
            return

        def on_confirm(cell: object) -> None:
            assert isinstance(cell, tuple)
            self._place_on(space_id, target, CardPicks(minor=picks.minor, stable_cell=cell))

        def on_cancel() -> None:
            self.note("取消選格。")

        self.push_screen(
            FarmScreen(
                player,
                self.look,
                legal=legal,
                title="選要蓋馬廄的格子",
                on_confirm=on_confirm,
                on_cancel=on_cancel,
            )
        )
        self.note("選 1 格牧場蓋免費馬廄：方向鍵選格後 Enter，Esc 取消。")

    def _ask_effect_cells(self, kind: str, remaining: int, on_done) -> None:
        """卡效犁田／蓋廄：把選到的格塞進 extras。"""
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            on_done()
            return
        player = self.game.players[turn]
        if kind == "plow":
            taken = set(self._pending_effect_plow)
            legal = legal_plow_cells(player, taken)
            title = "選卡效要犁的田"
        else:
            legal = legal_stable_cells(player)
            title = "選要蓋馬廄的格子"
        if not legal or remaining <= 0:
            on_done()
            return

        def on_confirm(cell: object) -> None:
            assert isinstance(cell, tuple)
            if kind == "plow":
                self._pending_effect_plow.append(cell)
            else:
                self._pending_effect_stable.append(cell)
            if remaining > 1:
                self._ask_effect_cells(kind, remaining - 1, on_done)
                return
            on_done()

        def on_cancel() -> None:
            on_done()

        self.push_screen(
            FarmScreen(
                player,
                self.look,
                legal=legal,
                title=title,
                on_confirm=on_confirm,
                on_cancel=on_cancel,
            )
        )
        self.note(f"{title}：方向鍵選格後 Enter。Esc 用已選的格。")

    def _ask_hearth_pay(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: CardPicks,
    ) -> None:
        """有火爐時蓋壁爐：問歸還還是付磚留下火爐。"""
        from oyster_omelette.effects import can_take_after_renovate
        from oyster_omelette.majors import can_take_major

        major_id = picks.major or ""
        options: list[tuple[str, CardPicks]] = [
            (
                "歸還火爐（免費）",
                CardPicks(major=major_id, minor="", return_fireplace=True),
            )
        ]
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        player = self.game.players[turn] if turn is not None else self.game.players[0]

        def can_pay() -> bool:
            return can_take_major(player, self.game.major_supply, major_id, return_fireplace=False)

        if space_id == "renovation":
            payable = can_take_after_renovate(player, can_pay)
        else:
            payable = can_pay()
        if payable:
            clay = COSTS.get(major_id, {}).get("clay", 0)
            options.append(
                (
                    f"付 {clay} 磚（留下火爐）",
                    CardPicks(major=major_id, minor="", return_fireplace=False),
                )
            )

        def on_confirm(index: int, space_id=space_id, target=target, options=options) -> None:
            self._place_on(space_id, target, options[index][1])

        self.push_screen(ChoiceScreen("壁爐：怎麼取得？", options, self.look, on_confirm))
        self.note("有火爐：可歸還免費換壁爐，或付磚把火爐留下。")

    def _ask_minor_pay(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: CardPicks,
        choices: list[tuple[str, str]],
    ) -> None:
        """次要有兩種付得起的費用時，問要付哪一種。"""
        options = [
            (
                label,
                CardPicks(major=picks.major or "", minor=picks.minor, minor_pay=pay),
            )
            for label, pay in choices
        ]
        title = f"{card_zh(picks.minor, self.look)}：付哪一種費用？"

        def on_confirm(index: int, space_id=space_id, target=target, options=options) -> None:
            self._place_on(space_id, target, options[index][1])

        self.push_screen(ChoiceScreen(title, options, self.look, on_confirm))

    def _place_on(
        self,
        space_id: str | None,
        target: tuple[int, int] | None,
        picks: PicksLike | None = None,
        cells: set[tuple[int, int]] | None = None,
    ) -> None:
        if not space_id:
            return
        self._clear_intent_extras()
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is not None:
            player = self.game.players[turn]
            pending = self._optional_card_queue(player, space_id, picks)
            if pending:
                self._ask_card_skips(space_id, target, picks, cells, pending)
                return
        self._commit_place(space_id, target, picks, cells)

    def _optional_card_queue(self, player, space_id: str, picks) -> list[str]:
        from oyster_omelette.effects import (
            optional_any_cards,
            optional_cards_on_space,
            optional_on_play,
            played_card_ids,
        )

        pending = optional_cards_on_space(player, space_id, self.game)
        pending.extend(optional_any_cards(self.game, player, space_id))
        if space_id in {"fences", "renovation_and_fences"} and "A016" in played_card_ids(player):
            pending.append("A016")
        if space_id == "day_laborer" and "A114" in played_card_ids(player) and self.game.round >= 6:
            pending.append("A114")
        if space_id in {"resource_market_3p", "resource_market_4p"} and "B156" in played_card_ids(
            player
        ):
            pending.append("B156")
        if isinstance(picks, CardPicks) and picks.occupation == "B123":
            pending.append("B123")
        if isinstance(picks, CardPicks) and picks.minor and optional_on_play(picks.minor):
            pending.append(picks.minor)
        return pending

    def _ask_card_skips(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        pending: list[str],
    ) -> None:
        from oyster_omelette.effects import OPTIONAL_PROMPTS
        from oyster_omelette.picks import FencePicks, merge_picks

        card_id = pending[0]
        rest = pending[1:]

        if card_id == "A016":
            options = [
                ("木頭不夠才用黏土（預設）", None),
                ("這次用黏土圍", True),
                ("這次只用木頭", False),
            ]
            title = "夯土：圍籬要用黏土嗎？"

            def on_clay(index: int) -> None:
                choice = options[index][1]
                extra = FencePicks(use_clay=choice)
                if picks is None:
                    merged = extra
                elif isinstance(picks, FencePicks):
                    merged = merge_picks(picks, extra)
                else:
                    merged = picks
                if rest:
                    self._ask_card_skips(space_id, target, merged, cells, rest)
                else:
                    self._commit_place(space_id, target, merged, cells)

            self.push_screen(ChoiceScreen(title, options, self.look, on_clay))
            return

        if card_id == "A114":
            options = [("拿小麥（預設）", False), ("拿蔬菜", True)]

            def on_crop(index: int) -> None:
                self._pending_prefer = options[index][1]
                if rest:
                    self._ask_card_skips(space_id, target, picks, cells, rest)
                else:
                    self._commit_place(space_id, target, picks, cells)

            self.push_screen(
                ChoiceScreen("季節工人：拿小麥還是蔬菜？", options, self.look, on_crop)
            )
            return

        if card_id == "B156":
            options = [("額外拿黏土（預設）", False), ("額外拿小麥", True)]

            def on_extra(index: int) -> None:
                self._pending_prefer = options[index][1]
                if rest:
                    self._ask_card_skips(space_id, target, picks, cells, rest)
                else:
                    self._commit_place(space_id, target, picks, cells)

            self.push_screen(
                ChoiceScreen("倉管：額外拿黏土還是小麥？", options, self.look, on_extra)
            )
            return

        if card_id == "A168":
            turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
            food = 0 if turn is None else self.game.players[turn].food
            options = [("免費羊（預設）", "sheep")]
            if food >= 1:
                options.append(("付 1 食買野豬", "wild_boar"))
            if food >= 2:
                options.append(("付 2 食買牛", "cattle"))
            options.append(("跳過", ""))

            def on_animal(index: int) -> None:
                choice = options[index][1]
                merged = picks
                if choice == "":
                    self._pending_skip.add("A168")
                else:
                    extra = CardPicks(buy_animal=choice)
                    if picks is None:
                        merged = extra
                    elif isinstance(picks, CardPicks):
                        merged = merge_picks(picks, extra)
                    else:
                        merged = picks
                if rest:
                    self._ask_card_skips(space_id, target, merged, cells, rest)
                else:
                    self._commit_place(space_id, target, merged, cells)

            self.push_screen(
                ChoiceScreen("馴獸教師：買哪一種動物？", options, self.look, on_animal)
            )
            return

        question = OPTIONAL_PROMPTS.get(card_id, "發動這張卡的效果？")
        options = [("做（預設）", False), ("跳過", True)]

        def on_confirm(index: int) -> None:
            if options[index][1]:
                self._pending_skip.add(card_id)
                if rest:
                    self._ask_card_skips(space_id, target, picks, cells, rest)
                else:
                    self._commit_place(space_id, target, picks, cells)
                return
            spec = CELL_OPTIONAL.get(card_id)
            if spec:
                kind, count = spec
                self._ask_effect_cells(
                    kind,
                    count,
                    lambda: (
                        self._ask_card_skips(space_id, target, picks, cells, rest)
                        if rest
                        else self._commit_place(space_id, target, picks, cells)
                    ),
                )
                return
            if card_id == "A003":
                self._ask_a003_occupations(space_id, target, picks, cells, rest, [])
                return
            if card_id == "A023":
                self._ask_a023_improvement(space_id, target, picks, cells, rest)
                return
            if card_id == "A150":
                self._ask_a150_build(space_id, target, picks, cells, rest)
                return
            if card_id == "A027":
                self._ask_a027_oven(space_id, target, picks, cells, rest)
                return
            if card_id == "A082":
                self._ask_a082_space(space_id, target, picks, cells, rest)
                return
            if card_id == "A095":
                self._ask_a095_improvement(space_id, target, picks, cells, rest)
                return
            if card_id == "A097":
                self._ask_a097_occupation(space_id, target, picks, cells, rest)
                return
            if card_id == "A128":
                self._ask_a128_room(space_id, target, picks, cells, rest)
                return
            if card_id == "A149":
                self._ask_a149_room(space_id, target, picks, cells, rest)
                return
            if rest:
                self._ask_card_skips(space_id, target, picks, cells, rest)
            else:
                self._commit_place(space_id, target, picks, cells)

        self.push_screen(ChoiceScreen(question, options, self.look, on_confirm))

    def _ask_a082_space(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
    ) -> None:
        from oyster_omelette.card_effects import BUILDING_ACCUM

        options: list[tuple[str, str]] = []
        for pile_id in BUILDING_ACCUM:
            space = self.game.space(pile_id)
            if space is None or space.accumulated < 4 or space.resource is None:
                continue
            caption = self.look.space_caption(pile_id)
            options.append((f"{caption}（{space.accumulated}）", pile_id))
        if not options:
            self._continue_skips(space_id, target, picks, cells, rest)
            return

        def on_pile(index: int) -> None:
            self._pending_effect_space = options[index][1]
            self._continue_skips(space_id, target, picks, cells, rest)

        self.push_screen(ChoiceScreen("工作證：從哪格拿 1 個？", options, self.look, on_pile))

    def _ask_a095_improvement(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
    ) -> None:
        from oyster_omelette.tui.card_select_view import GROUP_HEADER

        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        player = self.game.players[turn]
        items = []
        for label, card_id, enabled in improvement_options(self.game, player, self.look):
            if card_id == GROUP_HEADER:
                items.append((label, card_id, False))
                continue
            if enabled:
                items.append((label, card_id, True))
        if not any(on for _label, card_id, on in items if card_id != GROUP_HEADER):
            self._continue_skips(space_id, target, picks, cells, rest)
            return

        def on_confirm(index: int) -> None:
            card_id = items[index][1]
            if card_id in ALL_MAJORS:
                self._pending_effect_major = card_id
            elif card_id:
                self._pending_effect_minor = card_id
            self._continue_skips(space_id, target, picks, cells, rest)

        self.push_screen(CardSelectionModal("釣者：選要蓋的發展", items, self.look, on_confirm))

    def _ask_a097_occupation(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
    ) -> None:
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        player = self.game.players[turn]
        remaining = list(player.occupations_hand)
        if not remaining:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        if len(remaining) == 1:
            self._pending_occupations = remaining
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        items = [(card_zh(card_id, self.look), card_id) for card_id in remaining]

        def on_confirm(index: int) -> None:
            self._pending_occupations = [items[index][1]]
            self._continue_skips(space_id, target, picks, cells, rest)

        self.push_screen(
            CardSelectionModal("新生：選要免費打出的職業", items, self.look, on_confirm)
        )

    def _ask_a027_oven(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
    ) -> None:
        options: list[tuple[str, str]] = []
        if "clay_oven" in self.game.major_supply:
            options.append(("黏土爐", "clay_oven"))
        if "stone_oven" in self.game.major_supply:
            options.append(("石爐", "stone_oven"))
        if not options:
            self._continue_skips(space_id, target, picks, cells, rest)
            return

        def on_oven(index: int) -> None:
            self._pending_effect_major = options[index][1]
            self._ask_a027_bake(space_id, target, picks, cells, rest)

        self.push_screen(ChoiceScreen("設爐地：蓋黏土爐還是石爐？", options, self.look, on_oven))

    def _ask_a027_bake(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
    ) -> None:
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        grain = 0 if turn is None else self.game.players[turn].grain
        if grain <= 0:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        options: list[tuple[str, int | None]] = [(f"烤光 {grain} 顆", None)]
        for count in range(1, grain):
            options.append((f"只烤 {count} 顆", count))
        options.append(("不烤", 0))

        def on_bake(index: int) -> None:
            choice = options[index][1]
            if choice is not None:
                self._pending_effect_bake_grain = choice
            self._continue_skips(space_id, target, picks, cells, rest)

        self.push_screen(ChoiceScreen("設爐地：蓋爐後烤幾顆小麥？", options, self.look, on_bake))

    def _ask_a003_occupations(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
        picked: list[str],
    ) -> None:
        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        if len(picked) >= 3:
            self._pending_occupations = picked[:3]
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        player = self.game.players[turn]
        remaining = [card_id for card_id in player.occupations_hand if card_id not in picked]
        if not remaining or len(picked) + len(remaining) <= 3:
            self._pending_occupations = picked + remaining
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        items = [(card_zh(card_id, self.look), card_id) for card_id in remaining]
        title = f"裁紙刀：選第 {len(picked) + 1}／3 張職業"

        def on_confirm(index: int) -> None:
            card_id = items[index][1]
            self._ask_a003_occupations(space_id, target, picks, cells, rest, picked + [card_id])

        self.push_screen(CardSelectionModal(title, items, self.look, on_confirm))
        self.note("從手牌選 3 張，之後隨機免費打出其中 1 張。")

    def _ask_a023_improvement(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
    ) -> None:
        from oyster_omelette.card_effects import costs_at_least_one_stone
        from oyster_omelette.tui.card_select_view import GROUP_HEADER

        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        player = self.game.players[turn]
        raw = improvement_options(self.game, player, self.look)
        items = []
        for label, card_id, enabled in raw:
            if card_id == GROUP_HEADER:
                items.append((label, card_id, False))
                continue
            if enabled and costs_at_least_one_stone(card_id):
                items.append((label, card_id, True))
        if not any(enabled for _label, card_id, enabled in items if card_id != GROUP_HEADER):
            self._continue_skips(space_id, target, picks, cells, rest)
            return

        def on_confirm(index: int) -> None:
            card_id = items[index][1]
            if card_id in ALL_MAJORS:
                self._pending_effect_major = card_id
            elif card_id:
                self._pending_effect_minor = card_id
            self._continue_skips(space_id, target, picks, cells, rest)

        self.push_screen(
            CardSelectionModal("石材行：選要花石頭的發展", items, self.look, on_confirm)
        )
        self.note("必須花至少 1 石。灰階不可選。")

    def _ask_a150_build(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
    ) -> None:
        from oyster_omelette.effects import can_afford_room, played_card_ids

        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        actor = self.game.players[turn]
        holder = next(
            (
                player
                for player in self.game.players
                if player is not actor and "A150" in played_card_ids(player)
            ),
            None,
        )
        if holder is None:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        options: list[tuple[str, str]] = []
        if can_afford_room(holder) and legal_room_cells(holder):
            options.append(("蓋房", "rooms"))
        if holder.wood >= 2 and legal_stable_cells(holder):
            options.append(("蓋畜舍", "stables"))
        if legal_cells_for(holder, "fences"):
            options.append(("圍籬", "fences"))
        if not options:
            self._continue_skips(space_id, target, picks, cells, rest)
            return

        def on_kind(index: int) -> None:
            kind = options[index][1]
            self._ask_a150_cell(space_id, target, picks, cells, rest, holder, kind)

        self.push_screen(ChoiceScreen("場務：蓋房、畜舍還是圍籬？", options, self.look, on_kind))

    def _ask_a128_room(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
    ) -> None:
        from oyster_omelette.effects import can_afford_room, played_card_ids
        from oyster_omelette.farmyard import CellKind

        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        actor = self.game.players[turn]
        holder = next(
            (
                player
                for player in self.game.players
                if player is not actor and "A128" in played_card_ids(player)
            ),
            None,
        )
        if holder is None:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        material = holder.farm.house_material()
        if material == CellKind.CLAY_ROOM:
            holder.room_clay_discount = 1
        elif material == CellKind.STONE_ROOM:
            holder.room_stone_discount = 2
        try:
            affordable = can_afford_room(holder)
        finally:
            holder.room_clay_discount = 0
            holder.room_stone_discount = 0
        legal = legal_room_cells(holder)
        if not affordable or not legal:
            self._continue_skips(space_id, target, picks, cells, rest)
            return

        def on_cell(cell: object) -> None:
            assert isinstance(cell, tuple)
            self._pending_effect_build_cell = cell
            self._continue_skips(space_id, target, picks, cells, rest)

        def on_cancel() -> None:
            self._continue_skips(space_id, target, picks, cells, rest)

        self.push_screen(
            FarmScreen(
                holder,
                self.look,
                legal=legal,
                title="岸邊匠：選要蓋的房間",
                on_confirm=on_cell,
                on_cancel=on_cancel,
            )
        )

    def _ask_a149_room(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
    ) -> None:
        from oyster_omelette.effects import can_afford_room

        turn = self.god_actor if self.game.god_mode else self.game.whose_turn()
        if turn is None:
            self._continue_skips(space_id, target, picks, cells, rest)
            return
        player = self.game.players[turn]
        player.reed_discount = 1
        try:
            affordable = can_afford_room(player)
        finally:
            player.reed_discount = 0
        legal = legal_room_cells(player)
        if not affordable or not legal:
            self._continue_skips(space_id, target, picks, cells, rest)
            return

        def on_cell(cell: object) -> None:
            assert isinstance(cell, tuple)
            self._pending_effect_build_cell = cell
            self._continue_skips(space_id, target, picks, cells, rest)

        def on_cancel() -> None:
            self._continue_skips(space_id, target, picks, cells, rest)

        self.push_screen(
            FarmScreen(
                player,
                self.look,
                legal=legal,
                title="房屋藝人：選要蓋的房間",
                on_confirm=on_cell,
                on_cancel=on_cancel,
            )
        )

    def _ask_a150_cell(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
        holder,
        kind: str,
    ) -> None:
        if kind == "rooms":
            legal = legal_room_cells(holder)
            title = "場務：選要蓋的房間"
        elif kind == "stables":
            legal = legal_stable_cells(holder)
            title = "場務：選要蓋的畜舍"
        else:
            legal = legal_cells_for(holder, "fences")
            title = "場務：選要圍的格子"
        if not legal:
            self._continue_skips(space_id, target, picks, cells, rest)
            return

        def on_cell(cell: object) -> None:
            assert isinstance(cell, tuple)
            self._pending_effect_build = kind
            self._pending_effect_build_cell = cell
            self._continue_skips(space_id, target, picks, cells, rest)

        def on_cancel() -> None:
            self._continue_skips(space_id, target, picks, cells, rest)

        self.push_screen(
            FarmScreen(
                holder,
                self.look,
                legal=legal,
                title=title,
                on_confirm=on_cell,
                on_cancel=on_cancel,
            )
        )

    def _continue_skips(
        self,
        space_id: str,
        target: tuple[int, int] | None,
        picks: PicksLike | None,
        cells: set[tuple[int, int]] | None,
        rest: list[str],
    ) -> None:
        if rest:
            self._ask_card_skips(space_id, target, picks, cells, rest)
            return
        self._commit_place(space_id, target, picks, cells)

    def _commit_place(
        self,
        space_id: str | None,
        target: tuple[int, int] | None,
        picks: PicksLike | None = None,
        cells: set[tuple[int, int]] | None = None,
    ) -> None:
        if not space_id:
            return
        if self.game.god_mode:
            turn = self.god_actor
        else:
            turn = self.game.whose_turn()
        if turn is None:
            self.note("沒有人可以放了，按 R 回家。")
            return
        params = {
            "space_id": space_id,
            "target": target,
            "cells": cells,
            "picks": picks,
            **self._intent_extras(),
        }
        result = self._submit("place_worker", params)
        self._clear_intent_extras()
        if result.ok:
            extra = ""
            if target is not None:
                extra = f"（第{target[0] + 1}列第{target[1] + 1}格）"
            elif cells:
                spots = "、".join(f"第{row + 1}列第{col + 1}格" for row, col in sorted(cells))
                extra = f"（{spots}）"
            self.note(f"玩家{turn + 1}放到{self.look.space_caption(space_id)}{extra}。")
        else:
            self.note(f"不能放：{result.error_code}")


def main(argv: list[str] | None = None) -> None:
    import argparse

    parser = argparse.ArgumentParser(prog="oyster-omelette")
    parser.add_argument(
        "--theme",
        default=None,
        help="default（預設）、text，或自訂 JSON 路徑。也可用環境變數 OYSTER_THEME。",
    )
    parser.add_argument(
        "--trace",
        default=None,
        metavar="FILE",
        help="把按鍵、動作與提示寫進這個檔案，方便除錯。",
    )
    parser.add_argument(
        "--occupations",
        default=None,
        metavar="CARDS",
        help="指定職業手牌。玩家用分號隔開、卡號用逗號，例如 A117;A116,A090。空段表示那位維持洗牌。",
    )
    parser.add_argument(
        "--minors",
        default=None,
        metavar="CARDS",
        help="指定次要手牌，格式同 --occupations。例如 A004,A007;A008。",
    )
    parser.add_argument(
        "--host",
        action="store_true",
        help="本機開 WebSocket 伺服器，給其他終端機加入。",
    )
    parser.add_argument(
        "--join",
        default=None,
        metavar="URL",
        help="加入本機局，例如 ws://127.0.0.1:9473。",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"主機埠號，預設 {DEFAULT_PORT}。",
    )
    parser.add_argument(
        "--players",
        type=int,
        default=2,
        help="人數（熱座或主機開局）。預設 2。",
    )
    parser.add_argument(
        "--seat",
        type=int,
        default=None,
        metavar="N",
        help="座位從 1 起算。主機沒指定就是玩家 1；加入沒指定就坐第一個空位。",
    )
    args = parser.parse_args(argv)
    if args.host and args.join:
        parser.error("不能同時 --host 與 --join")
    if args.players < 1 or args.players > 4:
        parser.error("人數目前支援 1 到 4")
    seat_index = None
    if args.seat is not None:
        if args.seat < 1:
            parser.error("座位從 1 起算")
        seat_index = args.seat - 1
    from oyster_omelette.cards import parse_hand_spec

    occupations = parse_hand_spec(args.occupations) if args.occupations else None
    minors = parse_hand_spec(args.minors) if args.minors else None
    OysterOmeletteApp(
        theme=load_theme(args.theme),
        trace_path=args.trace,
        occupations=occupations,
        minors=minors,
        player_count=args.players,
        seat=seat_index,
        host=args.host,
        join=args.join,
        port=args.port,
    ).run()
