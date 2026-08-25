"""卡牌規則說明（中英雙語）資料檔。

獨立於卡片機制，方便整個抽換：中文先用烏嘎嘎譯本（database/ugg/text），
英文用 agricola-database.csv 修訂版欄。之後要換 AI 重譯或自訂翻譯，
只要改這張表（或改產生它的腳本），不用碰卡片機制。
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CardText:
    zh: str
    en: str


# 以卡號為鍵的中英說明。目前只接少數樣板卡跑通機制，其餘之後批次補。
CARD_TEXT: dict[str, CardText] = {
    "A002": CardText(
        zh="你立即犁1塊田。在你打出此卡後，將其傳給你左手邊的玩家，加入他的手牌中。",
        en="Immediately plow 1 field.",
    ),
    "A016": CardText(
        zh="當你打出此卡時，立即獲得1塊磚頭。當你建造柵欄時，可以支付磚頭來替代木頭。",
        en="When you play this card, you immediately get 1 clay. You can use clay instead of wood to build fences.",
    ),
    "A086": CardText(
        zh="當你打出此卡時，立即選擇獲得1根木頭或1份小麥。你的每個房間皆可安置1隻任意種類的動物，而非整棟房舍裡只能養一隻寵物。",
        en="When you play this card, you immediately get your choice of 1 wood or 1 grain. Instead of just 1 animal total, you can keep any 1 animal in each room of your house.",
    ),
    "A090": CardText(
        zh="一旦你住在石屋中，在每回合開始時，可以支付1份食物來犁1塊田。",
        en="Once you live in a stone house, at the start of each round, you can pay 1 food to plow 1 field.",
    ),
    "A116": CardText(
        zh="你每次使用一個木頭累積行動格時，額外獲得1根木頭。",
        en="Each time you use a wood accumulation space, you get 1 additional wood.",
    ),
    "B033": CardText(
        zh="當你打出此卡時，遊戲尚餘的每個完整回合（不含本回合），都讓你立即獲得1分紅利分數。直到遊戲結束，你不能再翻修房舍。",
        en="When you play this card, you immediately get 1 bonus point for each complete round left to play. You may no longer renovate your house.",
    ),
}


def card_text(card_id: str, lang: str) -> str:
    """回傳卡牌說明。lang 'en' 給英文原文，其餘給中文；沒資料回空字串。"""
    entry = CARD_TEXT.get(card_id)
    if entry is None:
        return ""
    if lang == "en":
        return entry.en
    return entry.zh
