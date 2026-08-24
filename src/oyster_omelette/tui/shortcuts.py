"""選項快選鍵：1~9、0（第 10 項）、之後接 A~Z。"""

SHORTCUT_KEYS = "1234567890abcdefghijklmnopqrstuvwxyz"


def option_number(index: int) -> str:
    """清單第 index 項的快選標號：1~9、0，之後 A~Z。"""
    if 0 <= index < len(SHORTCUT_KEYS):
        return SHORTCUT_KEYS[index].upper()
    return " "


def shortcut_index(character: str | None) -> int | None:
    """把快選字元轉成選項索引；不是快選鍵就回 None。"""
    if not character:
        return None
    lowered = character.lower()
    if lowered in SHORTCUT_KEYS:
        return SHORTCUT_KEYS.index(lowered)
    return None


__all__ = ["SHORTCUT_KEYS", "option_number", "shortcut_index"]
