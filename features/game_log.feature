Feature: 遊戲記錄
  領域把玩家做過的事記進 game.log，F8 只負責顯示。
  系統列（回合標題、翻開、收成）player_index 為 -1。
  玩家列用 0-based 索引。畫面加 P1 前綴與柔和顏色，不改領域字串。

  Background:
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 fences
    When 完成開局設置
    And 準備下一回合

  Scenario: 準備回合寫回合標題
    Then 遊戲記錄應包含「—— 第 1 回合 ——」
    And 該句應為系統列

  Scenario: 準備回合寫翻開的回合卡
    Then 遊戲記錄應包含「翻開「建造柵欄」」
    And 該句應為系統列

  Scenario: 放工人仍記玩家與格名
    When 玩家 1 放置工人到 forest
    Then 遊戲記錄應包含「玩家1」
    And 遊戲記錄應包含「森林」
    And 遊戲記錄應包含「拿到」
    And 遊戲記錄應包含「木頭」

  Scenario: 犁田記入記錄
    When 玩家 1 放置工人到 farmland
    Then 遊戲記錄應包含「犁了」

  Scenario: 收成寫標題與餵食
    When 所有家人回家
    And 進行收成
    Then 遊戲記錄應包含「—— 收成 ——」
    And 該句應為系統列
    And 遊戲記錄應包含「乞討」

  Scenario: 餵食煮羊後繁殖回原數仍記繁殖
    When 玩家 1 圍出一塊牧場
    And 玩家 1 已有壁爐
    And 玩家 1 身上有 2 食物
    And 玩家 1 身上有 3 羊
    And 進行收成
    Then 玩家 1 應有 3 羊
    And 遊戲記錄應包含「餵食」
    And 遊戲記錄應包含「繁殖」
    And 遊戲記錄應包含「綿羊+1」
    And 收成摘要應包含「繁殖」
