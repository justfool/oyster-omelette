"""卡牌規則說明（中英雙語）資料檔。

資料在 card_text_data.py（由 database/gen_card_text.py 從烏嘎嘎＋CSV 產生）。
這裡只提供存取，方便整個抽換：之後要換 AI 重譯或自訂翻譯，改資料檔
或重跑產生器即可，不碰卡片機制。
"""

from oyster_omelette.card_text_data import CARD_TEXT


def card_text(card_id: str, lang: str) -> str:
    """回傳卡牌說明。lang 'en' 給英文原文，其餘給中文；沒資料回空字串。"""
    entry = CARD_TEXT.get(card_id)
    if entry is None:
        return ""
    if lang == "en":
        return entry.en
    return entry.zh