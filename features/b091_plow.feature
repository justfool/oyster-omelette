Feature: B091 耕地助手
  打出耕地助手後，放日工除了拿 2 食物還能犁一塊田。
  不指定時自動犁第一塊合法空地；也可以指定要犁哪一格，指定不合法格會被拒。

  Scenario: 不指定時自動犁第一塊合法空地
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 B091
    And 玩家 1 放置工人到 day_laborer
    Then 上次放置應成功
    And 第 1 列第 2 格應是田地

  Scenario: 指定犁在第 3 列第 4 格
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 B091
    And 玩家 1 下次日工犁在第 3 列第 4 格
    And 玩家 1 放置工人到 day_laborer
    Then 上次放置應成功
    And 第 3 列第 4 格應是田地
    And 第 1 列第 2 格應是空地

  Scenario: 可以不犁只拿日工食
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 B091
    And 玩家 1 下次日工不犁田
    And 玩家 1 放置工人到 day_laborer
    Then 上次放置應成功
    And 第 1 列第 2 格應是空地

  Scenario: 不能犁在木屋上
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 B091
    And 玩家 1 下次日工犁在第 1 列第 1 格
    And 玩家 1 放置工人到 day_laborer
    Then 上次放置應失敗且原因包含 illegal_cell
    And day_laborer 應沒有人
