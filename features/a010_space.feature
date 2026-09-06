Feature: A010 木棚的打出格子
  A010 只能從「主要或次要改良」或「翻修」行動打出。
  玩家明示指定這張卡時，結果必須跟不傳方案的自動代打一樣。

  Scenario: 主要改良格不傳方案會自動打出 A010
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 major_or_minor
    When 完成開局設置
    And 準備下一回合
    And 公共供應沒有主要改良
    And 玩家 1 的次要手牌改為 A010
    And 玩家 1 身上有 2 木與 1 蘆葦
    And 玩家 1 放置工人到 major_or_minor
    Then 上次放置應成功
    And 玩家 1 的次要手牌不應包含 A010
    And 玩家 1 面前應有次要 A010
    And 玩家 1 應有 0 木
    And 玩家 1 應有 0 蘆葦
    And 玩家 1 的居住空間應為 3

  Scenario: 主要改良格明示指定 A010 也要打出
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 major_or_minor
    When 完成開局設置
    And 準備下一回合
    And 公共供應沒有主要改良
    And 玩家 1 的次要手牌改為 A010
    And 玩家 1 身上有 2 木與 1 蘆葦
    And 玩家 1 下次改良打次要 A010
    And 玩家 1 放置工人到 major_or_minor
    Then 上次放置應成功
    And 玩家 1 的次要手牌不應包含 A010
    And 玩家 1 面前應有次要 A010
    And 玩家 1 應有 0 木
    And 玩家 1 應有 0 蘆葦
    And 玩家 1 的居住空間應為 3
    And major_or_minor 應被玩家 1 佔領

  Scenario: 聚會所明示指定 A010 應拒絕且局面不變
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 的次要手牌改為 A010
    And 玩家 1 身上有 2 木與 1 蘆葦
    And 玩家 1 下次改良打次要 A010
    And 玩家 1 放置工人到 meeting_place
    Then 上次放置應失敗且原因包含 cannot_play_minor
    And meeting_place 應沒有人
    And 玩家 1 還可擺放 2 位家人
    And 玩家 1 的次要手牌應包含 A010
    And 玩家 1 面前不應有次要 A010
    And 玩家 1 應有 2 木
    And 玩家 1 應有 1 蘆葦

  Scenario: 打出 A010 後不能翻修
    Given 1 位玩家的農家樂修訂版
    And 回合卡依序為 major_or_minor 與 renovation
    When 完成開局設置
    And 準備下一回合
    And 公共供應沒有主要改良
    And 玩家 1 的次要手牌改為 A010
    And 玩家 1 身上有 2 木與 1 蘆葦
    And 玩家 1 下次改良打次要 A010
    And 玩家 1 放置工人到 major_or_minor
    And 所有家人回家
    And 準備下一回合
    And 玩家 1 身上有 2 黏土與 1 蘆葦
    And 玩家 1 放置工人到 renovation
    Then 上次放置應失敗且原因包含 cannot_renovate
    And 第 1 列第 1 格應是木屋
