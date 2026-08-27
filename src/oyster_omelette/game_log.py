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


def player_index_of(game, player) -> int:
    """從玩家物件反查索引；查不到回 -1，交給 record_log 略過。"""
    if game is None:
        return -1
    return game.players.index(player) if player in game.players else -1


def describe_goods(gains: dict[str, int]) -> str:
    """把資源增量寫成「木頭×3、食物×1」，只留正數。"""
    parts = [f"{RESOURCE_NAMES[name]}×{amount}" for name, amount in gains.items() if amount > 0]
    return "、".join(parts)
