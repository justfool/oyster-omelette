Feature: 住房方案總數要等於格上合計
  指定關哪一格牧場時，留下的動物數量必須跟格子上的合計相同。
  卡效給羊、豬、牛也要走住房，不能只加總數。

  Scenario: 指定小牧場拿牛時總數等於格上
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 圍出一塊牧場
    And 玩家 1 再圍出第 1 列第 3 格與第 1 列第 4 格的牧場
    And 玩家 1 身上有 2 羊
    And 玩家 1 拿 4 隻牛關在第 1 列第 2 格
    Then 玩家 1 應有 2 羊
    And 玩家 1 格上應有 2 羊
    And 玩家 1 應有 3 牛
    And 玩家 1 格上應有 3 牛

  Scenario: B166 已有寵物羊時買牛也要住房
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 B166
    And 玩家 1 身上有 1 羊
    And 玩家 1 身上有 3 食物
    And 玩家 1 放置工人到 grain_seeds
    Then 上次放置應成功
    And 玩家 1 應有 1 羊
    And 玩家 1 格上應有 1 羊
    And 玩家 1 應有 0 牛
    And 玩家 1 格上應有 0 牛
    And 玩家 1 應有 2 食物

  Scenario: A167 同次蓋房與畜舍給的羊在格子上
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 farm_expansion
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A167
    And 玩家 1 身上有 7 木與 2 蘆葦
    And 玩家 1 下次擴建蓋房也蓋畜舍
    And 玩家 1 放置工人到 farm_expansion
    Then 上次放置應成功
    And 玩家 1 應有 1 羊
    And 玩家 1 格上應有 1 羊
