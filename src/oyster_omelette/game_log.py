"""遊戲記錄：把玩家做過的事一行行記進 game.log。純資料，不碰畫面。"""

from dataclasses import dataclass

# 資源詞對齊 database/翻譯用語.md。
RESOURCE_NAMES = {
    "wood": "木頭",
    "clay": "磚頭",
    "reed": "蘆葦",
    "stone": "石頭",
    "grain": "小麥",
    "vegetable": "蔬菜",
    "food": "食物",
    "sheep": "綿羊",
    "wild_boar": "野豬",
    "cattle": "牛隻",
}


@dataclass(frozen=True)
class LogEntry:
    player_index: int  # -1 = 系統列；0..n-1 = 玩家
    text: str


def record_log(game, player_index: int, text: str) -> None:
    """記一筆（player_index 是 0-based；-1 是系統列）。超出範圍或沒有局就略過，記錄不能害遊戲炸。"""
    if game is None:
        return
    if player_index != -1 and not 0 <= player_index < len(game.players):
        return
    game.log.append(LogEntry(player_index, text))


def plain_game_log(log: list) -> str:
    """存檔用純文字：系統列原樣，玩家列加 P1。沒有 Rich 色碼。"""
    if not log:
        return "還沒有記錄。"
    lines = []
    for entry in log:
        if entry.player_index == -1:
            lines.append(entry.text)
        else:
            lines.append(f"P{entry.player_index + 1} {entry.text}")
    return "\n".join(lines)


_HARVEST_TITLE = "—— 收成 ——"
_SUMMARY_PREFIXES = (
    ("收田：", "收田"),
    ("餵食：", "餵食"),
    ("工坊：", "工坊"),
    ("繁殖：", "繁殖"),
)


def harvest_summary_text(game) -> str:
    """本回合最後一次收成區塊，排成每位玩家的變化。沒發生的項目不列。"""
    start = None
    for index, entry in enumerate(game.log):
        if entry.player_index == -1 and entry.text == _HARVEST_TITLE:
            start = index
    blocks = [f"第 {game.round} 回合收成"]
    if start is None:
        return blocks[0]
    by_player: dict[int, list[str]] = {}
    for entry in game.log[start + 1 :]:
        if entry.player_index == -1:
            break
        line = _summary_line(entry.text)
        if line is None:
            continue
        by_player.setdefault(entry.player_index, []).append(line)
    for index in range(len(game.players)):
        rows = by_player.get(index)
        if not rows:
            continue
        blocks.append("")
        blocks.append(f"玩家{index + 1}")
        blocks.extend(f"  {row}" for row in rows)
    return "\n".join(blocks)


def _summary_line(text: str) -> str | None:
    for prefix, label in _SUMMARY_PREFIXES:
        if text.startswith(prefix):
            return f"{label}  {text[len(prefix) :]}"
    if "乞討" in text:
        amount = text.rsplit("乞討", 1)[-1].strip()
        return f"乞討  {amount}"
    return None


def player_index_of(game, player) -> int:
    """從玩家物件反查索引；查不到回 -1，交給 record_log 略過。"""
    if game is None:
        return -1
    return game.players.index(player) if player in game.players else -1


def describe_goods(gains: dict[str, int]) -> str:
    """把資源增量寫成「木頭×3、食物×1」，只留正數。"""
    parts = [f"{RESOURCE_NAMES[name]}×{amount}" for name, amount in gains.items() if amount > 0]
    return "、".join(parts)


def describe_cell(row: int, col: int) -> str:
    return f"第{row + 1}列第{col + 1}格"


def farm_animal_map(farm) -> dict[tuple[int, int], tuple[str, int]]:
    """每格現有的動物種類與數量。"""
    placed = {}
    for row, line in enumerate(farm.cells):
        for col, cell in enumerate(line):
            if cell.animal and cell.animal_count > 0:
                placed[(row, col)] = (cell.animal, cell.animal_count)
    return placed


def animal_cell_gains(before: dict, after: dict) -> list[tuple[str, int, int, int]]:
    """after 比 before 多出來的動物，逐格列出 (種類, 數量, 列, 行)。"""
    gains = []
    for (row, col), (kind, count) in after.items():
        old_kind, old_count = before.get((row, col), (kind, 0))
        if old_kind != kind:
            gained = count
        else:
            gained = count - old_count
        if gained > 0:
            gains.append((kind, gained, row, col))
    return gains


def describe_animal_gains(gains: list[tuple[str, int, int, int]]) -> str:
    """寫成「綿羊×2到第1列第2格」。"""
    parts = [
        f"{RESOURCE_NAMES[kind]}×{amount}到{describe_cell(row, col)}"
        for kind, amount, row, col in gains
    ]
    return "、".join(parts)
