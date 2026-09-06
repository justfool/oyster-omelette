# Game engine 架構審查

## 摘要

**判定：保留目前的 dataclass＋普通函式架構，不建議重寫；擴充 Bubulcus 前，先收斂引擎的驗證、狀態生命週期與共用操作邊界。**

目前最大的問題不是檔案長，而是「同一件遊戲操作有數個不同完整度的入口」：一般行動、指定 picks、卡效、收成與 Session 各自處理部分驗證及副作用。單卡測試容易通過，卡片組合、指定位置或跨玩家操作卻會漏掉規則。下列八項依建議處理順序排列，將實際重現的缺陷與尚未證實造成正式遊戲故障的風險分開。

### 範圍與驗證方式

- 完整閱讀指定的 game、actions、effects、card_effects、cards、decks、picks、harvest、animals、farmyard、pastures、majors、scoring、board、game_log；Session 只看引擎呼叫、選擇暫存與快照邊界，未深入 net／TUI。
- 已讀 [TODO.txt:7–41](D:/work/toybox/oyster-omelette/TODO.txt#L7)：下一件為 Bubulcus，Artifex 已標為 120/120。已對照行動方案、卡效、動物、擴建、收成、計分、終局、Session 等相關 feature／單元測試。
- 以專案 `.venv/Scripts/python.exe -B` 執行記憶體內情境及獨立 import 驗證，沒有執行完整 pytest，也沒有修改程式、測試或專案文件。完整回歸由主對話執行。
- 工作樹原有 `.grok/` 與 `agricola_hotseat_server_client.md` 未追蹤項目，未觸碰。
- 這是現況架構審查，不是 diff 審查；未聲稱任何問題是最近變更新引入。

## 現況模組關係

| 區域 | 現況與依賴 |
| --- | --- |
| 局面與流程 | `Game`／`Player` 保存局面；`Game.place_worker` 串接 picks、actions、effects；prepare／return／harvest 維護回合旗標與工人。 |
| 行動 | `actions` 同時處理可用性、位置驗證、執行、卡效時機與文字紀錄；`picks` 定義六種家族方案，也包含驗證及畫面選項文字。 |
| 卡片 | `cards` 同時定義 Card、匯入牌庫、合併 CARDS、驗證前提／支付／發牌；`effects` 提供具名入口與靜態函式表；`card_effects` 保存單卡函式，但會回呼 actions、cards、majors。 |
| 農場 | `farmyard` 保存格子／房間／田／畜舍；`pastures` 用邊線推導牧場。兩者不是同一個「空格」概念。 |
| 動物與收成 | `animals` 同時維護平面動物總數與農場格子投影；`harvest` 依序收田、餵食、繁殖；`majors` 提供烹飪、烘烤、工坊與主發取得。 |
| 計分與紀錄 | `scoring` 讀上述狀態與效果；actions 又反向使用 scoring 的空格查詢。`game_log` 保存文字並由文字前綴反推收成摘要。 |
| 引擎邊界 | `session.GameServer` 以 Lock 包住提交與 deepcopy 快照；View 仍攜帶可呼叫規則函式的 `Game`，JSON 轉換手動列舉部分欄位。 |

關鍵依賴位置：[game.py:300–385](D:/work/toybox/oyster-omelette/src/oyster_omelette/game.py#L300)、[actions.py:401–443](D:/work/toybox/oyster-omelette/src/oyster_omelette/actions.py#L401)、[effects.py:216–235](D:/work/toybox/oyster-omelette/src/oyster_omelette/effects.py#L216)、[session.py:405–443](D:/work/toybox/oyster-omelette/src/oyster_omelette/session.py#L405)。

## 依優先順序的議題

### 1. 驗證與執行沒有共用同一份完整行動方案

- **severity：中（已證實正確性缺陷；優先處理）。**
- **file:line：** [game.py:339–373](D:/work/toybox/oyster-omelette/src/oyster_omelette/game.py#L339)、[picks.py:188–207](D:/work/toybox/oyster-omelette/src/oyster_omelette/picks.py#L188)、[actions.py:409–429](D:/work/toybox/oyster-omelette/src/oyster_omelette/actions.py#L409)、[effects.py:497–501](D:/work/toybox/oyster-omelette/src/oyster_omelette/effects.py#L497)、[card_effects.py:234–246](D:/work/toybox/oyster-omelette/src/oyster_omelette/card_effects.py#L234)。
- **description：** `place_worker` 先 resolve／驗證，`resolve_space` 又 resolve 一次；行動格身分直到執行才寫入 `acting_space_id`。A010 的可打格限制在驗證期讀不到正在選的格。另 CardPicks 的卡效座標沒有驗證，工人、占格、卡片移除已提交後才可能拋例外。
  - **已重現：** 同樣持有 A010、2 木 1 蘆，主發供應空，在 `major_or_minor` 傳 `CardPicks(major="", minor="A010")` 被拒絕為 `cannot_play_minor`，不傳 picks 卻成功打出。
  - **已重現：** A001 傳 `stable_cell=(99,99)` 拋 `IndexError`；工人由 2 變 1、格已占用、A001 已從手牌移除，`space_plan` 也殘留。這不是要求攔截所有程式錯誤，而是引擎對玩家指定座標沒有在提交前完成驗證。
  - **既有相容性：** [test_major_rules.py:21–35](D:/work/toybox/oyster-omelette/tests/unit/test_major_rules.py#L21) 明確接受「翻修成功、後續主發付不起就略過」；[test_expansion_explicit.py:29–41](D:/work/toybox/oyster-omelette/tests/unit/test_expansion_explicit.py#L29) 接受指定房間付不起時不改建畜舍。因此不能以全面交易回滾或一律拒絕部分成功取代現行語意。
- **suggestion：** 保留行動家族 picks。先讓驗證函式明確接收本次 `space_id`，修 A010；再逐家族補座標／數量驗證。讓入口只 resolve 一次，把該 plan 傳給 apply，apply 不重新選方案。後續用簡單回傳值表達「實際有蓋出主發」，避免執行失敗後仍跑蓋爐／井等後續副作用。正常輸入應在扣工人前確定合法；例外的暫存清理由 `try/finally` 保證，但不要把清理等同整局回滾。
- **必要測試：** A010 明示／自動一致；A001 越界／房間格／非指定合法牧場；拒絕時工人、占格、資源、手牌、紀錄皆不變；保留上述翻修與擴建的既有部分成功測試。
- **status：已證實，未修正。**

### 2. 農場可用格與畜舍上限沒有集中在最低共用操作

- **severity：中（已證實正確性缺陷）。**
- **file:line：** [farmyard.py:132–160](D:/work/toybox/oyster-omelette/src/oyster_omelette/farmyard.py#L132)、[farmyard.py:169–196](D:/work/toybox/oyster-omelette/src/oyster_omelette/farmyard.py#L169)、[farmyard.py:224–247](D:/work/toybox/oyster-omelette/src/oyster_omelette/farmyard.py#L224)、[actions.py:305–344](D:/work/toybox/oyster-omelette/src/oyster_omelette/actions.py#L305)。
- **description：** 牧場格仍為 `CellKind.EMPTY`；`can_place_field`／`can_place_room` 只看 kind，沒有排除牧場或畜舍。畜舍上限只寫在自動搜尋 `first_legal_stable`，多格指定分支直接寫 `cell.stable=True`。明示單格畜舍分支則沒使用 target，而是找第一個合法格。
  - **已重現：** 在 `(0,1)` 圍好牧場後，放工人到 farmland 並指定同格，成功把它變農田；牧場數 1→0，籬笆仍在。
  - **已重現：** 10 木＋指定五格＋`ExpandPicks(rooms=False, stables=True)` 成功蓋出五間畜舍。
  - **已重現：** 單格指定 `(2,4)` 的畜舍實際出現在 `(0,1)`。
  - **風險：** 每新增一張可蓋房／犁田／蓋廄的卡，都可能複製其中一種不完整判斷；修 actions 單一分支不會修到其他入口。
- **suggestion：** 將「適合放田／放房／放畜舍」整理成農場普通查詢函式；牧場占用由既有 `pasture_cells` 判定，不另存重複牧場旗標。增加有上限檢查的指定格畜舍操作，讓自動與明示、多格與卡效共用。小步先修一種占用衝突，再修畜舍上限，再修 target；不要順便全面改寫圍籬演算法。
- **必要測試：** 房間、農田、未圍畜舍、牧場間的合法／非法覆蓋矩陣；0／3／4 間畜舍搭配單格與多格；指定格必須命中；拒絕不扣資源；既有「牧場內可蓋畜舍」保持成立。
- **status：已證實，未修正。**

### 3. 正常遊戲階段守門分散，Session 可以繞過收成協議

- **severity：中（已證實正確性缺陷）。**
- **file:line：** [game.py:190–239](D:/work/toybox/oyster-omelette/src/oyster_omelette/game.py#L190)、[game.py:262–298](D:/work/toybox/oyster-omelette/src/oyster_omelette/game.py#L262)、[session.py:494–537](D:/work/toybox/oyster-omelette/src/oyster_omelette/session.py#L494)。
- **description：** `declare_harvest` 有工作階段、收成回合與是否已收成檢查，`Game.harvest` 沒有相同守門；Session 的 `harvest` 又只檢查 harvested。準備下一回合只擋 work_phase／第 14 回合，未要求收成回合完成收成。
  - **已重現：** 正常模式第 1 回合仍在工作時，`GameClient.submit("harvest")` 回成功，`work_phase=True` 與 `harvested=True` 同時成立，且已扣食物／加討飯。
  - **已重現：** 第 4 回合回家後未收成，提交 prepare_round 成功進第 5 回合。
  - **重要限制：** 現有 [features/harvest.feature:6–49](D:/work/toybox/oyster-omelette/features/harvest.feature#L6) 與 [tests/steps/conftest.py:89–91](D:/work/toybox/oyster-omelette/tests/steps/conftest.py#L89) 直接在情境中呼叫寬鬆的 `Game.harvest`。不能直接把舊入口加嚴後聲稱「只重構、不改行為」。
- **suggestion：** 在引擎新增具名的正常流程驗證／提交入口，由 Session 薄轉接；既有收成執行函式暫留為情境與 god mode 的低階能力。prepare、return、declare、harvest 共用一份正常階段規則，先集中判斷，不必立刻引入龐大狀態機。是否再以簡單 phase enum 取代多個布林值，等相容測試補齊後才決定。
- **必要測試：** 準備→工作→回家→收成→下一回合；工作中／非收成回合拒絕正常收成；未完成全員宣告不得越過；第 14 回合不能續開；god mode 與既有情境入口仍可作測試設定。
- **status：正常提交入口缺陷已證實；底層寬鬆入口有既有用途，需保留相容。**

### 4. 暫時卡效狀態沒有呼叫層級與玩家歸屬，巢狀行動／多人收成會相互覆蓋

- **severity：中（已證實卡片組合與多人選擇缺陷）。**
- **file:line：** [game.py:90–94](D:/work/toybox/oyster-omelette/src/oyster_omelette/game.py#L90)、[actions.py:409–443](D:/work/toybox/oyster-omelette/src/oyster_omelette/actions.py#L409)、[card_effects.py:1981–1992](D:/work/toybox/oyster-omelette/src/oyster_omelette/card_effects.py#L1981)、[card_effects.py:2501–2517](D:/work/toybox/oyster-omelette/src/oyster_omelette/card_effects.py#L2501)、[session.py:510–545](D:/work/toybox/oyster-omelette/src/oyster_omelette/session.py#L510)。
- **description：** `space_plan`、`acting_space_id`、`built_rooms_this_action`、`built_stables_this_action` 等放在 Game／Player 上。A129 會重入 `resolve_space`，內層歸零外層計數，結束時把方案設 None 而不是還原外層。`skip_cards` 與卡效座標佇列則是全局暫存，收成宣告每次都載入再清空，沒有保存到宣告玩家。
  - **已重現：** 同次擴建一間房與一間畜舍，有 A167 時得到 1 羊；再加入排在前面的 A129 後，巢狀小麥行動把建設計數清為 0，A167 不給羊。
  - **已重現：** 雙人收成，玩家 1 有 A061、1 小麥、足夠食物且提交 `skip_cards=["A061"]`；玩家 2 隨後提交預設宣告，真正收成時 A061 仍烤掉玩家 1 的小麥。
- **suggestion：** 第一小步在可重入的結算入口保存／還原本次暫存（`try/finally`），補卡片組合測試。下一步把動作內計數、當前格與方案改為明確參數／簡單結果資料，而不是新增通用 Choice 或事件脈絡框架。收成的卡文選擇比照 feed_plans 以玩家索引保存，全部到齊才讀取並清空；座標也應有使用者與一次操作的生命週期。
- **必要測試：** A129＋A167 與不同出牌順序；巢狀主發／打牌後外層方案不消失；第一位／最後一位玩家跳過 A061 均有效；重送宣告、失敗提交與下回合不得沿用舊選擇。
- **status：已證實，未修正。此處是同步重入及資料歸屬問題，不是已證實的執行緒競爭。**

### 5. 動物容量預估、實際排放與卡片給動物沒有共用一份方案

- **severity：中（已證實狀態不一致）。**
- **file:line：** [animals.py:55–107](D:/work/toybox/oyster-omelette/src/oyster_omelette/animals.py#L55)、[animals.py:128–193](D:/work/toybox/oyster-omelette/src/oyster_omelette/animals.py#L128)、[animals.py:211–247](D:/work/toybox/oyster-omelette/src/oyster_omelette/animals.py#L211)、[card_effects.py:126–136](D:/work/toybox/oyster-omelette/src/oyster_omelette/card_effects.py#L126)、[card_effects.py:932–936](D:/work/toybox/oyster-omelette/src/oyster_omelette/card_effects.py#L932)。
- **description：** `remaining_for` 依自動順序計算容量，`sync_animals` 另寫一次配置並支援 prefer_cell，但沒有驗證配置剩餘數量。`grant` 直接增加動物總數而不經住房，只有野豬另跑 after_animals。結果計分讀平面總數、A134 等卡讀格子，兩者可互相矛盾。
  - **已重現：** 一塊 1 格牧場＋一塊 2 格牧場，先養 2 羊，再指定小牧場拿 4 牛；回傳 `(4,0,0)`，總數為 2 羊 4 牛，實際格上只有 2 羊 3 牛。容量先用自動方案算，實際卻換成另一方案。
  - **已重現：** 起始農場用 house_animals 正常養 1 羊後，B166 在小麥種子買牛；總數成 1 羊 1 牛，但格上只有原本寵物羊，沒有牧場／畜舍容納牛。
- **suggestion：** 保留平面動物欄位，新增普通 `default_*_plan`／驗證／`apply_*` 住房操作：同一份配置同時計算留下、煮掉、跑掉及位置，apply 只照做。一般拿動物與卡效拿動物逐批接入；卡文額外容量要明列其存放位置／卡上存量，不能把所有「未出現在農場格上」都一律判定為非法。
- **必要測試：** 不等容量牧場＋混合種類＋指定位置；新動物與既有動物均不得消失；B166、排程動物與一般累積格的住房一致；A011／A148 額外容量；繁殖不烹煮；一般住房動物總數等於格上合計。
- **status：已證實，未修正。**

### 6. 共用操作停留在格子修改層，卡效必須自己補費用、時機與後續效果

- **severity：中（已證實漏扣費、漏獎勵與漏後續動作）。**
- **file:line：** [card_effects.py:2259–2284](D:/work/toybox/oyster-omelette/src/oyster_omelette/card_effects.py#L2259)、[card_effects.py:2034–2045](D:/work/toybox/oyster-omelette/src/oyster_omelette/card_effects.py#L2034)、[actions.py:173–185](D:/work/toybox/oyster-omelette/src/oyster_omelette/actions.py#L173)、[effects.py:400–404](D:/work/toybox/oyster-omelette/src/oyster_omelette/effects.py#L400)、[effects.py:542–548](D:/work/toybox/oyster-omelette/src/oyster_omelette/effects.py#L542)、[card_effects.py:2244–2256](D:/work/toybox/oyster-omelette/src/oyster_omelette/card_effects.py#L2244)。
- **description：** 一般圍籬會驗費／扣費／呼叫 after_fence，A150 只用 `enclose_one_pasture`；一般蓋烤爐在 actions 補立即烘烤，A023 只呼叫 take_major。A144 函式內雖掃所有持有者，入口卻只對「行動者自己有 A144」才呼叫，外層過濾讓跨玩家邏輯失效。
  - **已重現：** A150 持有人 0 木、無法蓋房或畜舍，別人賣藝後仍免費多出 1 塊牧場。卡文提供一般建造動作，沒有免付圍籬費用；見 [card_text_data.py:609–612](D:/work/toybox/oyster-omelette/src/oyster_omelette/card_text_data.py#L609)。
  - **已重現：** 玩家 1 持 A144，玩家 2 正常圍出第 3 塊牧場，玩家 2 未領到 3 蘆，牌上蘆葦未移除。既有 [test_artifex_d6_rules.py:214–224](D:/work/toybox/oyster-omelette/tests/unit/test_artifex_d6_rules.py#L214) 只測持有者自己達標。
  - **已重現：** A023 採石後買到 clay_oven，持有的 1 小麥與食物完全不變；一般行動不傳 picks 的預設會立即烤麵包。
- **suggestion：** 每次只抽一種具名完整操作，例如「支付並圍出指定形狀」或「取得主要改良並處理取得後效果」，由普通行動與卡效共用；免費／折扣由明確參數或具體費用方案表達。A144 改登錄明確的 `AFTER_ANY_FENCE`／`AFTER_ANY_PLOW` 類型靜態表，參照既有 AFTER_ANY_ROOMS，不做字串 dispatch。不要把所有時機迴圈統一成事件引擎。
- **必要測試：** 一般行動與卡效建設的支付／供應／時機一致；A150 0 木不圍、材料夠正常扣費；A144 自己／別人達標、只發一次、不追溯；卡效與一般動作蓋爐、蓋井的後續效果一致；免費建設卡不得被誤扣一般費用。
- **status：已證實，未修正。**

### 7. Card 資料與正式規則沒有形成可靠的單一來源，牌庫還有匯入順序依賴

- **severity：中（已證實正式計分缺陷及開發者使用障礙）；其餘為擴牌風險。**
- **file:line：** [cards.py:15–27](D:/work/toybox/oyster-omelette/src/oyster_omelette/cards.py#L15)、[cards.py:75–81](D:/work/toybox/oyster-omelette/src/oyster_omelette/cards.py#L75)、[cards.py:122–123](D:/work/toybox/oyster-omelette/src/oyster_omelette/cards.py#L122)、[cards.py:140–253](D:/work/toybox/oyster-omelette/src/oyster_omelette/cards.py#L140)、[decks/artifex.py:3](D:/work/toybox/oyster-omelette/src/oyster_omelette/decks/artifex.py#L3)、[decks/base.py:63–64](D:/work/toybox/oyster-omelette/src/oyster_omelette/decks/base.py#L63)、[card_effects.py:962–963](D:/work/toybox/oyster-omelette/src/oyster_omelette/card_effects.py#L962)。
- **description：** Card 已有 vp，`occupation_points` 卻仍把所有職業／次要各算 1 分；B033 靠 -4 bonus 補出 -3，表示正式資料與玩具規則混在一起。`_meets_prereq` 未認得的前提最後回 True，牌庫擴充寫錯字會悄悄放行。牌庫從 cards 匯入建構函式，cards 又立即匯入全部牌庫。
  - **已重現：** 正常支付並打出 `B036` 後，Card.vp=4，`score_player(...)["cards"]` 卻是 1。不是單純資料未讀到，而是正式計分仍採玩具卡通則。
  - **已重現：** 新 Python process 直接 `import oyster_omelette.decks.artifex` 拋 partially initialized module 的 ImportError；先匯入 game/cards 則可運作。這會阻礙獨立牌庫檢查工具或單檔測試，不代表既有遊戲啟動必然故障。
  - **未發生的風險：** 新 prereq 字串錯字會被當無限制；CARDS 字典合併也沒有防止重複 id 覆蓋。未宣稱目前已存在未知前提或重複正式卡 id。
- **suggestion：** 先新增正式牌面 VP 測試，將玩具卡既有 1 分明確移到玩具資料，正式牌讀 Card.vp；同步處理 B033 補償，不能機械替換導致重複扣分。接著把 Card 與簡單建構函式移到不匯入牌庫／effects 的小型資料模組，cards 繼續負責合併與操作。最後加牌庫契約測試：id 唯一、kind／resource／prereq 可識別、各種前提都有對應驗證。保留手寫資料與普通 predicate，不做卡文 DSL。
- **必要測試：** 正式 0／1／2／3／4／負分卡、旅行卡不留場、卡片 bonus 與牌面分分離；B033 正確總分；玩具既有分數不變；每個 deck 在獨立 process 第一個匯入可成功；未知前提拒絕或明確報資料錯誤。
- **status：兩項缺陷已證實；資料契約風險未證實在現有牌庫發生。**
- **註解附註（severity：suggestion）：** [cards.py:75](D:/work/toybox/oyster-omelette/src/oyster_omelette/cards.py#L75)、[cards.py:86](D:/work/toybox/oyster-omelette/src/oyster_omelette/cards.py#L86) 記錄匯入先後／舊測試與 TUI 相容歷史；[effects.py:1–7](D:/work/toybox/oyster-omelette/src/oyster_omelette/effects.py#L1) 重述架構規約。建議相關重構時刪除歷史敘述，僅保留非顯而易見的限制；規約以 Agents.md 為準。status：已確認，未修改，不獨立排一輪全庫註解清洗。

### 8. View／紀錄是衍生表示，卻帶有完整引擎或可反推語意的外觀

- **severity：低（已證實紀錄遺漏）；快照與鎖粒度為風險／suggestion，不宣稱正式伺服器已失去狀態。**
- **file:line：** [session.py:112–143](D:/work/toybox/oyster-omelette/src/oyster_omelette/session.py#L112)、[session.py:180–232](D:/work/toybox/oyster-omelette/src/oyster_omelette/session.py#L180)、[session.py:291–319](D:/work/toybox/oyster-omelette/src/oyster_omelette/session.py#L291)、[session.py:411–438](D:/work/toybox/oyster-omelette/src/oyster_omelette/session.py#L411)、[harvest.py:209–231](D:/work/toybox/oyster-omelette/src/oyster_omelette/harvest.py#L209)、[game_log.py:48–91](D:/work/toybox/oyster-omelette/src/oyster_omelette/game_log.py#L48)。
- **description：**
  - **已重現紀錄缺陷：** 3 羊、容量 3、有爐、2 食物收成，餵食煮 1 羊、之後繁殖回 3 羊。實際有繁殖，但 `animals_before` 取自餵食前，最後淨差 0，沒有「繁殖」紀錄；收成摘要因此也看不到。
  - **已確認快照不等價：** JSON 往返後 `round_goods` 的整數回合 key 變字串、A040 tokens 的 set 變 list，動態 `chapel_owner` 未帶回。這些目前是給 View 的資料，不是正式存檔；不應把它報成「伺服器排程已遺失」。但 View.game 是真正 Game 類別，若用它預估引擎動作或將 codec 當存檔，結果會失真。
  - **鎖／複製檢查：** `view_for` 在 Lock 內 deepcopy 全局（含累積 log）後才遮蔽秘密，`apply` 亦持同把 Lock 跑完整規則。鎖有防止讀寫不一致的用途、deepcopy 有隔離 client 修改的用途，不能直接判定為不必要；目前未量測出效能故障，也未發現此路徑的死結。風險是快照成本隨歷史增加並占住提交鎖。
- **suggestion：** 先讓收成各階段回傳／記住該階段的實際增減，至少把繁殖 before 移至餵食後，保留原文字輸出。需要穩定摘要時，在簡單 LogEntry 或收成結果加具名數量欄位，由同份資料生成文字；不做 event sourcing。View 應明確是唯讀投影，不當可續跑存檔；先補實際需要的欄位與型別還原測試，再決定是否改用獨立平面 View dataclass。快照最佳化先量測，不為減少一個 deepcopy 破壞隔離，也不要在沒有一致性方案時把複製任意移出鎖。
- **必要測試：** 餵食減羊後又繁殖仍有繁殖摘要；卡效產生的變化不可錯歸餵食；本地／JSON View 的必要查詢相同；round_goods、tokens、動態所有者的明確 codec 契約；修改 View 不影響 server；隱藏手牌與回合卡不洩漏；長 log 下的快照時間再決定是否最佳化。
- **status：紀錄缺陷與 codec 差異已重現；伺服器資料毀損、執行緒競爭與效能瓶頸未證實。**
- **註解附註（severity：suggestion）：** [session.py:180–181](D:/work/toybox/oyster-omelette/src/oyster_omelette/session.py#L180) 的「完整局面」容易讓呼叫者誤認為可續跑快照；[animals.py:61–65](D:/work/toybox/oyster-omelette/src/oyster_omelette/animals.py#L61) 說會改 counts，實際先複製到 remaining；[actions.py:1](D:/work/toybox/oyster-omelette/src/oyster_omelette/actions.py#L1) 保留「還沒做完格子」的開發歷史。建議就地改成簡短且正確的用途／限制，避免註解描述已不存在的行為。status：已確認，未修改。

## 值得保留的架構

1. **平面資源與 dataclass 局面。** 玩家狀態容易用情境測試設定，不必引入 Goods 聚合物件或繼承樹。問題是動態欄位與生命週期不明，不是 dataclass 本身。
2. **具名卡效時機＋靜態表。** `after_*`、`bonus_*`、共享計分、支付短路各有不同回傳語意；維持各自迴圈比通用 dispatch 容易確認規則。優先修表的適用玩家範圍，不急著抽每個相似迴圈。
3. **行動家族 picks 與 default/apply/入口。** FeedPlan 已接近此模式，應擴充一致性，而非另寫手動／自動兩套引擎。
4. **牧場由籬笆邊線推導。** 不增加另一份可漂移的牧場清單；先共用「是否已使用」與合法建設查詢。
5. **純領域測試與玩家可讀 feature。** 已有不少測試精確鎖住不傳方案的行為，適合漸進重構；新測試應增加跨入口、跨卡、跨玩家與失敗不變性，而不是全面改寫既有場景。
6. **Session 的單一寫入者方向。** 保留 server 執行規則、client 讀投影的邊界；此次沒有必要深入或重做網路／TUI。

## 不建議的過度設計

- 不建議為了 card_effects 的長度改成每卡一個 class／檔案，或使用繼承、decorator、Visitor、事件匯流排。
- 不建議以字串 dispatch、通用 Choice、統一 `**kwargs` 隱藏不同操作的規則。
- 不建議先建完整交易／回滾／重播平台。先做輸入驗證、同一份方案、暫存還原、明確副作用；已有部分成功語意須保留。
- 不建議先做全域資源攔截器。建材增量、支付、拿動物、烘烤的時機不同，應保留具名操作。
- 不建議立刻把所有局面改不可變或增加快取。3×5 農場計算小，先修正確性；快照與卡效量測後才談最佳化。
- 不建議將此次範圍擴至 TUI。`theme.SPACE_NAMES` 保留既有名稱來源；與顯示有關的重構可以等引擎輸出穩定再處理。

## 小步執行順序

每個項目都應是獨立可驗收增量：**先新增 feature／單元測試 → 在舊程式確認真正紅燈 → 最少實作 → 原場景維持綠 → 主對話全套回歸與 commit。** 不修改已綠 feature 句子，也不要在同一個 commit 混資料搬家與規則修正。

| 順序 | 單次交付範圍 | 這一步不做 |
| --- | --- | --- |
| 1 | A010 明示／自動一致；下一增量補 A001 指定位置的提交前驗證。 | 不改全部牌庫前提，不全面交易回滾。 |
| 2 | 禁止田／房覆蓋牧場；接著各自修畜舍上限與指定位置。 | 不重寫圍籬搜尋，不重排農場。 |
| 3 | 正常 Session 提交接引擎流程守門，禁止跳過收成及工作中收成。 | 不破壞情境用低階收成／god mode，不改 feature 文句。 |
| 4 | 巢狀行動恢復外層暫存；另一增量保存逐玩家收成卡文選擇。 | 不建 Choice／事件框架。 |
| 5 | 抽同一份住房方案，先修指定牧場總數不一致，再逐張接卡效給動物。 | 不換成 Goods，不一次重做所有動物卡。 |
| 6 | A150 支付圍籬與一般操作共用；A144 跨玩家表；卡效取得烤爐後續，各自驗收。 | 不一次搬完 card_effects。 |
| 7 | 正式牌面 VP 與玩具相容分開；再解開 Card／deck import，補牌庫契約。 | 不引入卡文解析 DSL，不更改發牌來源預設。 |
| 8 | 修繁殖紀錄差額；釐清 View codec 使用範圍，按實際查詢補投影與必要型別。 | 不做正式存檔／事件重播，不先重構 Lock。 |

### 開發者體驗與其他檢查結論

- 已證實的開發者體驗障礙是 **牌庫獨立匯入失敗**，列於第 7 項。
- 本次沒有變更 env vars、secrets 來源、port 或建置步驟；未發現需要另行提出的此類現況問題。未深入 net，亦未聲稱完成網路設定稽核。
- 指定引擎模組為 Python，沒有 Rust `unwrap()`／`clone()` 問題；實際 Lock 與 deepcopy 已在第 8 項區分必要隔離與未證實的效能風險。

**總結：這個專案適合「把同一規則收進同一個普通函式、把一次選擇變成一份可驗證方案」的重構，而不是導入更多框架。先修跨入口不一致，再擴牌庫，效益最高。**
