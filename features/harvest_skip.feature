Feature: 收成跳過卡文按玩家保存
  兩人收成時，先宣告者的 skip_cards 不能被後宣告者蓋掉。
  單人同一筆宣告就收成時，跳過仍有效。

  Scenario: 玩家1跳過A061後玩家2預設宣告，小麥不被烤
    Given 2 位玩家的熱座局
    When 熱座進行到第 4 回合回家後
    And 玩家 1 已打出次要 A061
    And 玩家 1 已有主要改良 clay_oven
    And 玩家 1 身上有 1 小麥
    And 玩家 1 身上有 4 食物
    And 玩家 2 身上有 4 食物
    And 玩家 1 熱座宣告收成並跳過 A061
    And 玩家 2 熱座宣告收成
    Then 上次提交應成功
    And 玩家 1 應有 1 小麥

  Scenario: 單人跳過A061仍有效
    Given 1 位玩家的熱座局
    When 熱座進行到第 4 回合回家後
    And 玩家 1 已打出次要 A061
    And 玩家 1 已有主要改良 clay_oven
    And 玩家 1 身上有 1 小麥
    And 玩家 1 身上有 4 食物
    And 玩家 1 熱座宣告收成並跳過 A061
    Then 上次提交應成功
    And 玩家 1 應有 1 小麥
