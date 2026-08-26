Feature: 播種可以指定角落的田
    在「糧食生產」（sow_and_or_bake）行動時，玩家可以指定哪一格空田要播小麥
    或播蔬菜，而不是一次自動把所有空田播滿。播完該格有作物，手頭種子扣掉。

  Scenario: 指定一格播小麥
    Given 2 位玩家的農家樂修訂版
    And 回合卡依序為 sow_and_or_bake 與 fences
    When 完成開局設置
    And 玩家 1 的第 1 列第 2 格是農田
    And 準備下一回合
    And 玩家 1 身上有 1 小麥
    And 玩家 1 下次播種只在第 1 列第 2 格播小麥
    And 玩家 1 放置工人到 sow_and_or_bake
    Then 上次放置應成功
    And 玩家 1 應有 0 小麥
    And 第 1 列第 2 格田上應有 3 小麥