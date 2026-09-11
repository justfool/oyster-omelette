# reviews

規則審核與程式碼 review 紀錄。檔名格式 `YYYY-MM-DD-<主題>.md`。
新的 review 開新檔，舊檔不編輯（頂多加註記）。

- `2026-08-19-rules-and-bdd.md`：修訂版基本規則對照程式碼、BDD feature 覆蓋盤點。含尾段「處理方式」對 12 條規則審核與 54 條 BDD 缺口逐條定案。
- `2026-08-20-fixes-and-picks-design.md`：對 8/19 之後三個修改 commit（畜舍累乘、圍籬折扣、加格 ③／④ 互斥）與策略模式設計文件的 review。含 A1 圍籬 15 段上限實測 bug 與建議加入的 feature 紅線。
- `2026-08-21-picks-tracer-review.md`：A1／A9 修正確認、`FeedPlan`／`Picks` 策略模式落地 review。真的要修剩兩條：S3（target-stop 政策層次）、S1（方案傳遞方式差異寫進 doc）。
- `2026-08-24-weekend-multi-ai-review.md`：週末 Grok/deepseek/主對話 50 個 commit 的整體 review。Picks 擴充 4 連發做得好但 dataclass 到 13 欄位該拆；experiment 分支的 CardListModal 骨架值得挑回主線；database/ugg/ 336 張卡文資料已備、下一步接 CardWidget。
- `2026-09-08-card-optional-tui.md`：235 張已接卡效自動／需交互盤點。後來已改：A030 等同模式＋A024（`4b68a45`）、A168／A071／B104（`4ef0344`）、細節代打 A003／A023／A027／A082／A095／A097／A128／A149／A150／A151／A152 與 B091 可不犁只拿食。A093／A129／A137 只有做／跳過。
- 畫面該做／不該做已收成 `tui_design.md`（2026-08-27）。`agricola_tui_spec.md` 標作廢。
