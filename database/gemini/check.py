"""檢查 database/gemini/text/ 的 96 張卡翻譯 JSON。

用法：uv run python database/gemini/check.py
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from oyster_omelette.cards import BASE_CARDS

TEXT_DIR = Path(__file__).resolve().parent / "text"

MINOR_KEYS = [
    "牌名",
    "類型",
    "先決條件",
    "費用",
    "是否傳遞",
    "勝利點數",
    "紅利分數",
    "牌組",
    "卡片ID",
    "說明",
    "card_type",
]
OCC_KEYS = ["牌名", "類型", "是否傳遞", "紅利分數", "牌組", "卡片ID", "說明", "card_type", "人數"]

# 「黏土」只允許出現在既有卡名與格名「黏土坑」；「菜」只允許卡名「菜販」。
CLAY_ALLOWED = {"黏土堆", "黏土屋匠", "黏土窪", "黏土坑"}


def main() -> int:
    errors = []
    ids = {card.id for card in BASE_CARDS}
    files = sorted(TEXT_DIR.glob("*.json"))
    if len(files) != len(ids):
        errors.append(f"檔案數 {len(files)} != 基本盒 {len(ids)} 張")

    for card in BASE_CARDS:
        path = TEXT_DIR / f"{card.id}.json"
        if not path.exists():
            errors.append(f"{card.id}: 檔案不存在")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{card.id}: JSON 解析失敗 {exc}")
            continue
        keys = OCC_KEYS if card.kind == "occupation" else MINOR_KEYS
        if list(data) != keys:
            errors.append(f"{card.id}: 欄位順序或內容不符 {list(data)}")
        if data.get("牌名") != card.name_zh:
            errors.append(f"{card.id}: 牌名 {data.get('牌名')} != {card.name_zh}")
        if data.get("卡片ID") != f"{card.id}*":
            errors.append(f"{card.id}: 卡片ID 應為 {card.id}*")
        if not data.get("說明", "").strip():
            errors.append(f"{card.id}: 說明空白")

    for path in files:
        text = path.read_text(encoding="utf-8")
        if re.search(r"(?<![一-龥])穀(?![一-龥])", text):
            errors.append(f"{path.name}: 出現單獨『穀』")
        if "灶" in text:
            errors.append(f"{path.name}: 出現『灶』")
        if "圈地" in text:
            errors.append(f"{path.name}: 出現『圈地』")
        if "結束階段" in text:
            errors.append(f"{path.name}: 出現『結束階段』（應為回家階段）")
        if "家庭成員" in text:
            errors.append(f"{path.name}: 出現『家庭成員』（應為農夫）")
        if re.search(r"(?<!蔬)菜", text):
            allowed = any(name in text for name in ("菜販",)) and text.count("菜") == (
                text.count("菜販") + text.count("蔬菜")
            )
            if not allowed:
                errors.append(f"{path.name}: 出現非『蔬』開頭的『菜』")
        if "黏土" in text:
            outside = text
            for name in CLAY_ALLOWED:
                outside = outside.replace(name, "")
            if "黏土" in outside:
                errors.append(f"{path.name}: 說明文出現『黏土』")

    if errors:
        print("\n".join(errors))
        return 1
    print(f"OK：{len(files)} 張卡全部通過檢查")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
