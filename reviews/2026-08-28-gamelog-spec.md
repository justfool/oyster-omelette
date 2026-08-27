# 遊戲記錄改善規格（2026-08-28）

架構師：Grok 4.6。實作交給 GLM 5.3 Flash。**實作者不准 git commit。**

這份寫死這一增量要做／不要做。完成後主對話驗收：`uv run pytest` 全綠、`uv run ruff check` 過。

## 現況

- 領域：`game.log` 是 `list[tuple[int, str]]`，`record_log(game, player_index, text)` 寫入。負索引會被丟掉。
- 有記：放工人（`玩家N → 格名`）、正數增量（`拿到…`）、打職業／次要、翻修、圍籬、蓋房／馬廄、生育、收成乞討／繁殖。
- 沒記：回合分隔、翻開回合卡、犁／播／烤、主要發展、收田、餵食吃了什麼。
- TUI：F8 modal 整列 Rich 色名 `blue/red/green/yellow`（太銳）。整份塞一個 `Static`，不捲到最新。後續行只靠顏色認人。

F9 軌跡是按鍵除錯，**不要跟 F8 混。**

## 原則

- 領域記、TUI 只渲染。不要在 Textual 重寫「發生了什麼」。
- 不要事件匯流排、decorator、`on_`／`emit`。
- 用語對齊 `database/翻譯用語.md`。
- 已綠 feature 句子不准改。現有單元測試語意維持：`玩家1`＋格名、`拿到`、`乞討`、`繁殖`、`翻修`、`圍`、打出卡號與中文名仍要在 log 文字裡。
- **TDD 不可跳過**：先寫／改測試 → 跑紅 → 才改實作 → 再綠。
- 對使用者、註解、feature 句子用台灣繁體。

## 資料形狀

把 `game.log` 改成 `list[LogEntry]`。`LogEntry` 平面 frozen dataclass，放 `game_log.py`：

```python
@dataclass(frozen=True)
class LogEntry:
    player_index: int  # -1 = 系統列；0..n-1 = 玩家
    text: str
```

`record_log` 仍是唯一寫入口：

- `player_index == -1`：系統列，要能寫進去。
- `player_index` 超出玩家範圍（且不是 -1）：略過，不能炸。
- `game is None`：略過。

舊測試若拆 `for _, text in game.log` 改成讀 `.text`。不要另做第二套 log。

## 領域要記的新事件

### 系統列（player_index = -1）

在 `Game.prepare_round`：**`self.round += 1` 之後**記：

1. `—— 第 N 回合 ——`（N 用加完後的回合數）
2. 若這次翻出回合卡：`翻開「中文格名」`（`SPACE_NAMES`）

在 `harvest()` 開頭（真正跑收成時）記：`—— 收成 ——`

不要記：每回合累積格補貨、回家（會洗版）。

### 行動細節（維持現有放工人／拿到行）

`玩家N → 格名` 與 `拿到…` 保留。另外：

| 時機 | 建議句子（可微調，關鍵詞要在） |
|---|---|
| 犁田成功（犁田格、耕作、B091 順手犁若走同一支） | `犁了 1 塊農田` |
| 播種成功 | `播種：小麥×2`（用 `describe_goods`，只列實際播下去的作物） |
| 烤麵包成功 | `烤麵包：小麥×N` |
| 蓋主要發展 | `蓋了主要發展：火爐`（名稱用 `MAJOR_NAMES`，貴的火爐／壁爐帶 `(*)`） |

記在行動家族函式／`take_major`／`bake_best` 回傳後，不要在 `farmyard`  primitive 裡撒 log（卡效也會呼叫 primitive）。犁田記在真正 `place_field` 成功的那層行動函式即可。

職業費用、卡文「可以」跳過、別人回合的卡效：**這一增量不做。**

### 收成三段

對每位玩家，有發生才記（沒發生就不要空行）：

1. **收田**：`take_crops` 前後差，正數才記。`收田：小麥×2、蔬菜×1`
2. **餵食**：`feed_player` 前後消耗（食物／小麥／蔬菜／動物）。有消耗：`餵食：食物×4`。有新乞討：同一句或下一句必須含 `乞討` 與張數。現有「餵不起，乞討 N」可併進這段，但測試仍要找得到 `乞討`。
3. **繁殖**：維持現有 `繁殖：綿羊+1` 這類。沒生就不要記。

餵飽也要有餵食行（現在只在乞討才出聲）。

## TUI

檔案：`tui/game_log_view.py`（可小改 `app.py` 的 F8 開關，不必大改）。

### 認人

- 玩家行前面加 `P1`／`P2`／`P3`／`P4`（1-based），再接原文。領域字串不要改成 P1。
- 系統列不加 P，用淡色。

### 顏色（柔和，但仍對得上工人色點）

遊戲工人是 🔵🔴🟢🟡。F8 **不要**再用 saturated 的 Rich `blue/red/green/yellow`。用 hex（Rich markup 支援 `[#rrggbb]`），深色終端機可讀、色相仍是藍／紅／綠／黃：

| 玩家 | 工人 | F8 色 |
|---|---|---|
| 1 | 🔵 | `#8FB4D9` |
| 2 | 🔴 | `#E89B9B` |
| 3 | 🟢 | `#8FBF9A` |
| 4 | 🟡 | `#D9C47A` |
| 系統 | — | dim，例如 `#8A8A8A` 或 Rich `dim` |

色碼寫成具名常數（`PLAYER_COLORS`），測試斷言用這些常數或 hex，不要再鎖死 `blue`。

### 捲動

modal 打開後捲到最底（最新）。`VerticalScroll.scroll_end()` 在 mount／compose 後呼叫即可。

### 不要

- 篩選、搜尋、匯出、時間戳
- 把完整 log 塞進主畫面狀態列（狀態列仍是「剛才」一句）

## 測試

新增 `features/game_log.feature`（Gherkin 關鍵字英文、句子台灣繁體）＋ `tests/steps/test_game_log.py`。單元測試檔名不要跟 steps 撞名：現有 `test_game_log_rules.py`／`test_game_log_view.py` 繼續擴。

至少覆蓋：

1. 準備後 log 有「第 N 回合」；有翻開則有「翻開「…」」。
2. `record_log(..., -1, ...)` 寫得進；非法正索引仍略過。
3. 放森林：仍有 `玩家1` 與 `森林`，且有拿到木頭。
4. 犁田／播種／烤麵包／蓋主發：對應關鍵詞出現。
5. 收成：有收田（若有作物）、有餵食、乞討時有「乞討」、繁殖時有「繁殖」。
6. 渲染：P1–P4 前綴、系統列無 P、四色為上表 hex 且互異、空 log 仍「還沒有記錄」。
7. F8 仍能開關 modal。

跑測試確認先紅再寫實作。`uv run pytest` 全綠。`uv run ruff check`。

## 不做清單

- 卡效在別人回合、跳過「可以」、回合開始拿資源、延遲貨物
- 累積格補貨、回家列
- 事件匯流排、Choice 框架
- 改已綠 feature 句子
- git commit（主對話才 commit）
- 動 TUI 主題工人 emoji

## 檔案範圍（盡量只碰這些）

- `src/oyster_omelette/game_log.py`
- `src/oyster_omelette/game.py`（prepare_round、place_worker 維持）
- `src/oyster_omelette/harvest.py`
- `src/oyster_omelette/actions.py`（犁／播／烤／主發若從這裡走）
- `src/oyster_omelette/majors.py`（`take_major`／`bake_best` 記 log）
- `src/oyster_omelette/tui/game_log_view.py`
- `tests/unit/test_game_log_rules.py`、`tests/unit/test_game_log_view.py`
- `features/game_log.feature`、`tests/steps/test_game_log.py`
- `TODO.txt`：F8 那行補一句「回合標題／收成三段／柔和色」（日期 2026-08-28）

`farmyard.py` 不要為了 log 加副作用。

## 驗收

主對話檢查：

- 規格每一條都有對應測試或明確不做
- 顏色不是 `blue/red/green/yellow`
- 系統列存在且不蓋玩家色
- 現有 log 關鍵詞回歸仍綠
- 子代理人沒有 commit
