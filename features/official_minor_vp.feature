Feature: 正式次要讀牌面分數
  正式次要改良的終局卡片分讀 Card.vp，不再每張一律 1 分。
  職業這一增量仍各算 1 分。玩具次要維持既有 1 分。
  B033 牌面 -3，不要再用 -4 補償以免重複扣。

  Scenario: 玻璃瓶牌面 4 分
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 B036
    Then 玩家 1 的卡片計分應為 4

  Scenario: 支付並打出玻璃瓶仍是 4 分
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 的次要手牌改為 B036
    And 玩家 1 身上有 2 黏土
    And 玩家 1 身上有 2 食物
    And 玩家 1 打出次要 B036
    Then 玩家 1 的卡片計分應為 4

  Scenario: 0 分正式次要不算 1 分
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 A016
    Then 玩家 1 的卡片計分應為 0

  Scenario: 荷蘭風車牌面 2 分
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 A063
    Then 玩家 1 的卡片計分應為 2

  Scenario: 小聖堂牌面 3 分
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 A039
    Then 玩家 1 的卡片計分應為 3

  Scenario: 羊毛毯牌面 0、木屋紅利 3 不另加 1
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 A038
    Then 玩家 1 的卡片計分應為 3

  Scenario: 玩具運木車仍是 1 分
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 wood_cart
    Then 玩家 1 的卡片計分應為 1

  Scenario: 職業樵夫仍是 1 分
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出職業 wood_collector
    Then 玩家 1 的卡片計分應為 1

  Scenario: 壁爐架牌面 -3 不再額外扣 4
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 B033
    Then 玩家 1 的卡片計分應為 -3

  Scenario: 玻璃瓶與壁爐架牌面分加總
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 B036
    And 玩家 1 已打出次要 B033
    Then 玩家 1 的卡片計分應為 1
