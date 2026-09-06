Feature: 牧場格不能改成田或房間
  圍起來的空地是牧場，格子種類仍是空地，但不能再犁成田或蓋成房間。
  指定牧場格耕田或只蓋房時要拒絕，工人不放出去，牧場仍在。
  牧場裡仍可以蓋畜舍。

  Scenario: 指定耕在牧場上應拒絕且牧場仍在
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 圍出一塊牧場
    And 玩家 1 把工人放到 farmland 的第 1 列第 2 格
    Then 上次放置應失敗且原因包含 illegal_cell
    And farmland 應沒有人
    And 玩家 1 還可擺放 2 位家人
    And 玩家 1 的牧場數應為 1
    And 第 1 列第 2 格應在牧場裡
    And 第 1 列第 2 格應是空地

  Scenario: 不指定耕地時不會自動耕在牧場上
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 圍出一塊牧場
    And 玩家 1 放置工人到 farmland
    Then 上次放置應成功
    And 玩家 1 的牧場數應為 1
    And 第 1 列第 2 格應在牧場裡
    And 第 1 列第 2 格應是空地
    And 第 1 列第 3 格應是田地

  Scenario: 指定只蓋房在牧場上應拒絕且牧場仍在
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 farm_expansion
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 圍出一塊牧場
    And 玩家 1 身上有 5 木與 2 蘆葦
    And 玩家 1 把工人放到 farm_expansion 只蓋房在第 1 列第 2 格
    Then 上次放置應失敗且原因包含 illegal_cell
    And farm_expansion 應沒有人
    And 玩家 1 還可擺放 2 位家人
    And 玩家 1 應有 5 木
    And 玩家 1 應有 2 蘆葦
    And 玩家 1 的房間數應為 2
    And 玩家 1 的牧場數應為 1
    And 第 1 列第 2 格應在牧場裡
    And 第 1 列第 2 格應是空地

  Scenario: 牧場裡仍可蓋畜舍
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 圍出一塊牧場
    And 玩家 1 身上有 2 木
    And 玩家 1 放置工人到 farm_expansion
    Then 上次放置應成功
    And 第 1 列第 2 格應有畜舍
    And 第 1 列第 2 格應在牧場裡
    And 玩家 1 的牧場數應為 1
    And 玩家 1 的動物容量應為 5
