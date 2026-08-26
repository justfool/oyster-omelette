"""從烏嘎嘎＋CSV 產生卡牌中英說明資料檔。

讀 database/ugg/text/*.json（中文）與 database/agricola-database.csv（英文），
產出 src/oyster_omelette/card_text_data.py 的 CARD_TEXT。之後換 AI 重譯或
自訂翻譯，改資料檔或重跑這支腳本即可，不碰卡片機制。
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from oyster_omelette.cards import CARDS

ROOT = Path(__file__).resolve().parent.parent
UGG_DIR = ROOT / "database" / "ugg" / "text"
CSV_PATH = ROOT / "database" / "agricola-database.csv"
OUT = ROOT / "src" / "oyster_omelette" / "card_text_data.py"


def normalize_zh(text: str) -> str:
    """烏嘎嘎用語統一：「穀」改「小麥」、「菜」（非「蔬」開頭）改「蔬菜」。"""
    text = text.replace("穀物", "小麥").replace("穀種", "小麥").replace("穀", "小麥")
    return re.sub(r"(?<!蔬)菜", "蔬菜", text)


def main() -> None:
    csv_map: dict[tuple[str, str], str] = {}
    with open(CSV_PATH, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["Edition"] != "Revised":
                continue
            deck = row["Deck"].strip()
            num = row["Number"].strip()
            if deck in ("A", "B"):
                csv_map[(deck, num)] = row["Text"]

    entries = []
    missing_ugg = []
    missing_en = []
    for cid in sorted(CARDS):
        if not (cid.startswith("A") or cid.startswith("B")):
            continue
        ugg_path = UGG_DIR / f"{cid}.json"
        if not ugg_path.exists():
            missing_ugg.append(cid)
            continue
        zh = normalize_zh(json.loads(ugg_path.read_text(encoding="utf-8"))["說明"])
        en = csv_map.get((cid[0], str(int(cid[1:]))))
        if not en:
            missing_en.append(cid)
            continue
        entries.append((cid, zh, en))

    lines = ['"""產生的卡牌中英說明。由 database/gen_card_text.py 產生，勿手改。"""']
    lines.append("")
    lines.append("from dataclasses import dataclass")
    lines.append("")
    lines.append("")
    lines.append("@dataclass(frozen=True)")
    lines.append("class CardText:")
    lines.append("    zh: str")
    lines.append("    en: str")
    lines.append("")
    lines.append("")
    lines.append("CARD_TEXT: dict[str, CardText] = {")
    for cid, zh, en in entries:
        lines.append(f'    "{cid}": CardText(')
        lines.append(f'        zh={zh!r},')
        lines.append(f'        en={en!r},')
        lines.append("    ),")
    lines.append("}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {len(entries)} entries to {OUT}")
    if missing_ugg:
        print("missing ugg:", missing_ugg)
    if missing_en:
        print("missing en:", missing_en)


if __name__ == "__main__":
    main()