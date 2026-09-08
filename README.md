# oyster-omelette

農家樂（修訂版 2016）的終端機版本。不是 2007 原版、不是家庭版。

代號取自台灣小吃**蚵仔煎**的英文 *oyster omelette*，不是拼音。

開發進度與規則完成度見 `TODO.txt`。牌庫細項見 `TODO-deck-*.txt`。畫面該做／不該做見 `tui_design.md`。

## 怎麼跑

需要 [uv](https://docs.astral.sh/uv/) 與 Python 3.12。終端機建議用 Windows Terminal。

```powershell
cd D:\work\toybox\oyster-omelette
uv sync --group dev
uv run oyster-omelette
uv run pytest
uv run ruff check
uv run ruff format --check
```

```powershell
uv run oyster-omelette
uv run oyster-omelette --theme text
uv run oyster-omelette --theme default
$env:OYSTER_THEME = "text"
```

測某張卡可指定開局手牌（玩家用分號隔開、卡號用逗號；指定的放最前，不足補滿 7 張；沒寫到的玩家維持洗牌）：

```powershell
uv run oyster-omelette --minors A004,A007
uv run oyster-omelette --occupations A117 --minors A004
uv run oyster-omelette --minors A004;A008 --occupations A117;A116
```

本機多人（WebSocket，各開一個終端機）。四人局例如：

```powershell
uv run oyster-omelette --host --players 4
uv run oyster-omelette --join ws://127.0.0.1:9473 --seat 2
uv run oyster-omelette --join ws://127.0.0.1:9473 --seat 3
uv run oyster-omelette --join ws://127.0.0.1:9473 --seat 4
```

主機預設當玩家 1，埠號預設 9473（可用 `--port` 改）。`--seat` 從 1 起算；加入時省略座位會坐第一個空位。沒加 `--host`／`--join` 仍是同一畫面熱座。

自訂主題可傳一份 JSON（會疊在 `default` 或指定的 `base` 上）：

```json
{ "name": "mine", "base": "default", "icons": { "wood": "W", "forest": "F" } }
```

```powershell
uv run oyster-omelette --theme D:\path\mine.json
```

沒指定時使用內建 **`default`** 主題（資源與行動格用接近的 emoji，中文名稱寫在旁邊）。完整圖示表在 `src/oyster_omelette/themes/default.json`，複製後改圖示即可。遊戲內按 `T` 可在 default／文字主題之間切換。主題可改工人圖示（`worker_1`…`worker_4`）與未翻開卡（`face_down`）。

## 怎麼玩

畫面做成**桌遊板**，不是純文字清單。

- **行動板**在正中，每一格是獨立可選的 widget。上面是**固定區**（2 人 10 格；3／4 人加格也在這），下面是**回合卡區**（翻開的卡一張張出現，沒翻的只顯示背面，不洩漏卡名）。
- **方向鍵**在格子之間移動；選中格會粗框／反白。
- **Enter** 或 **空白鍵**放工人；佔用格會站上該玩家的工人圖示（預設 🔵／🔴／🟢／🟡）。
- 滑鼠停在上方玩家區（建材／作物／動物／農夫／卡片）會顯示細節。農夫區的 🙋 是「還能派工」。
- **I** 或 **D** 看目前選取格的細部說明（效果、累積量、誰佔用、要不要選農場格）。
- **資源列**分成建材、作物、動物、農夫、卡片。
- 農場平常在右側迷你圖；按 `M` 或需要選格的行動會展開 **3×5 大圖**，方向鍵選格、Enter 確認。圍籬／馬廄可用空白鍵標記多格。
- 下方狀態列是「目前選取」＋「剛才動作」。
- 數字／字母快捷鍵仍可當備援。上帝模式（`G`）才看得到未翻開回合卡名稱。

犁田、建造柵欄、擴建農場、耕作：先選行動格再自動展開農場大圖，方向鍵選格後 Enter。擴建會先問要蓋房還是馬廄。

選卡（職業／主要發展／次要發展）是左側清單、右側詳情。費用或前提不足的卡灰階不可選。詳情按 `L` 切換中／英文。

### 快捷鍵

| 按鍵 | 作用 |
| --- | --- |
| ↑↓←→ | 選行動格；選農場格時改選 3×5 大圖 |
| Tab／Shift+Tab | 循環選行動格 |
| Enter／空白 | 放工人；選農場格時確認該格。圍籬／馬廄大圖裡空白鍵改為標記多格 |
| Esc | 取消選農場格或關閉 modal |
| I／D | 目前選取格的細部說明 |
| P | 準備回合（翻開下一張回合卡） |
| R | 回家；收成回合回家後再按＝這位玩家自動收成 |
| H | 這位玩家手動收成（餵食／工坊／繁殖） |
| S | 計分表 |
| L | 結算畫面把遊戲記錄存成檔（`logs/oyster-時間.txt`） |
| C | 職業手牌（含已打出，只能看） |
| V | 次要發展手牌（含已打出，只能看） |
| U | 隨時發動的卡（A071 清田鏟、B104 夢羊人） |
| J | 主要發展供應 |
| M | 展開／收合農場大圖 |
| G | 上帝模式 |
| N | 上帝模式換操作者 |
| T | 切換 default／文字主題 |
| F8 | 遊戲記錄 |
| F9 | 除錯軌跡 |
| ? | 按鍵說明 |
| Q | 離開 |
| 1–9、a–c… | 備援：直接對應行動格；選單裡則是快選項 |

選卡／選項清單的快選編號：1–9、0（第 10 項），之後 A–Z。

## 開發方式：BDD + TDD

新功能都走同一圈，不先寫一大坨實作。規則與慣例見 `AGENTS.md`。

1. **BDD**：在 `features/` 用 Gherkin 寫玩家看得到的行為（中文句子、英文關鍵字）。
2. **步驟會紅**：在 `tests/steps/` 對上 Given / When / Then。
3. **TDD**：在 `tests/unit/` 補最小單元測試（例如某一格、某一張計分表）。
4. **最少實作**：只寫剛好讓測試變綠的程式。
5. **重整**：命名與重複整理一下，不預先做下一張卡。
6. **TUI 最後動**：畫面只呼叫領域函式，規則不寫進 Textual。

關鍵字用英文 `Feature` / `Given` / `When` / `Then`，是為了讓 pytest-bdd 穩定解析；句子本身用台灣繁體中文。

```
features/                 給人讀的規格
tests/steps/              規格對應的步驟
tests/unit/               格子、計分、圍籬這類小測試
src/oyster_omelette/      遊戲規則（純 Python，不 import Textual）
src/oyster_omelette/tui/  只有畫面
```
