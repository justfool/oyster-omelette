Feature: A001 免費畜舍必須指定合法的 1 格牧場
  打出 A001 可立即免費蓋 1 間畜舍，但只能蓋在恰好 1 格的牧場裡。
  指定不合法的格子要在放工人前拒絕，不能拋例外，也不能先扣工人或把旅行卡傳走。

  Scenario: 指定 1 格牧場就蓋在那格
    Given 2 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 圍出一塊牧場
    And 玩家 1 的次要手牌改為 A001
    And 玩家 1 下次打出次要 A001 把畜舍蓋在第 1 列第 2 格
    And 玩家 1 放置工人到 meeting_place
    Then 上次放置應成功
    And 第 1 列第 2 格應有畜舍
    And 玩家 1 的次要手牌不應包含 A001
    And 玩家 1 面前不應有次要 A001
    And 玩家 2 的次要手牌應包含 A001

  Scenario: 指定越界格子應拒絕且局面不變
    Given 2 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 圍出一塊牧場
    And 玩家 1 的次要手牌改為 A001
    And 玩家 1 下次打出次要 A001 把畜舍蓋在第 99 列第 99 格
    And 玩家 1 放置工人到 meeting_place
    Then 上次放置應失敗且原因包含 illegal_cell
    And meeting_place 應沒有人
    And 玩家 1 還可擺放 2 位家人
    And 玩家 1 的次要手牌應包含 A001
    And 玩家 1 面前不應有次要 A001
    And 玩家 2 的次要手牌不應包含 A001
    And 第 1 列第 2 格應是空地

  Scenario: 指定木屋格應拒絕且局面不變
    Given 2 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 圍出一塊牧場
    And 玩家 1 的次要手牌改為 A001
    And 玩家 1 下次打出次要 A001 把畜舍蓋在第 1 列第 1 格
    And 玩家 1 放置工人到 meeting_place
    Then 上次放置應失敗且原因包含 illegal_cell
    And meeting_place 應沒有人
    And 玩家 1 還可擺放 2 位家人
    And 玩家 1 的次要手牌應包含 A001
    And 第 1 列第 1 格應是木屋

  Scenario: 指定兩格牧場裡的一格應拒絕
    Given 2 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 圍出一塊兩格牧場
    And 玩家 1 的次要手牌改為 A001
    And 玩家 1 下次打出次要 A001 把畜舍蓋在第 1 列第 2 格
    And 玩家 1 放置工人到 meeting_place
    Then 上次放置應失敗且原因包含 illegal_cell
    And meeting_place 應沒有人
    And 玩家 1 還可擺放 2 位家人
    And 玩家 1 的次要手牌應包含 A001
    And 第 1 列第 2 格應是空地
