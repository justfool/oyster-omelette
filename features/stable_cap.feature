Feature: 畜舍上限與指定格子
  每位玩家最多 4 間畜舍。多格指定也要守這個上限。
  明示只蓋畜舍時，指定哪一格就蓋在哪一格，不能改去第一塊合法空地。
  已經 4 間還指定再蓋，整格拒絕、不扣木頭、工人不放出去。

  Scenario: 指定五格最多蓋四間
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 farm_expansion
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 身上有 10 木
    And 玩家 1 把工人放到 farm_expansion 只蓋畜舍在第 1 列第 2 格、第 1 列第 3 格、第 1 列第 4 格、第 1 列第 5 格與第 2 列第 2 格
    Then 上次放置應成功
    And 玩家 1 的畜舍數應為 4
    And 第 1 列第 2 格應有畜舍
    And 第 1 列第 3 格應有畜舍
    And 第 1 列第 4 格應有畜舍
    And 第 1 列第 5 格應有畜舍
    And 第 2 列第 2 格不應有畜舍
    And 玩家 1 應有 2 木

  Scenario: 指定第 3 列第 5 格就蓋在那格
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 farm_expansion
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 身上有 2 木
    And 玩家 1 把工人放到 farm_expansion 只蓋畜舍在第 3 列第 5 格
    Then 上次放置應成功
    And 第 3 列第 5 格應有畜舍
    And 第 1 列第 2 格不應有畜舍
    And 玩家 1 應有 0 木

  Scenario: 已有四間再指定一格應拒絕且不扣木
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 farm_expansion
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已蓋 4 間畜舍
    And 玩家 1 身上有 2 木
    And 玩家 1 把工人放到 farm_expansion 只蓋畜舍在第 3 列第 5 格
    Then 上次放置應失敗且原因包含 cannot_build_room
    And farm_expansion 應沒有人
    And 玩家 1 還可擺放 2 位家人
    And 玩家 1 應有 2 木
    And 玩家 1 的畜舍數應為 4
    And 第 3 列第 5 格不應有畜舍

  Scenario: 已有三間指定兩格只再蓋一間
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 farm_expansion
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已蓋 3 間畜舍
    And 玩家 1 身上有 4 木
    And 玩家 1 把工人放到 farm_expansion 只蓋畜舍在第 1 列第 5 格與第 2 列第 2 格
    Then 上次放置應成功
    And 玩家 1 的畜舍數應為 4
    And 第 1 列第 5 格應有畜舍
    And 第 2 列第 2 格不應有畜舍
    And 玩家 1 應有 2 木
