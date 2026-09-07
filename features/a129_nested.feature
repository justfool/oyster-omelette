Feature: A129 巢狀行動不得清掉同次建設
  A167 在同一次擴建蓋了房又蓋畜舍時給 1 羊。
  A129 會連用小麥種子，不能因此把外層的房／畜舍計數歸零。

  Scenario: 只有 A167 擴建房與畜舍得到 1 羊
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 farm_expansion
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A167
    And 玩家 1 身上有 7 木與 2 蘆葦
    And 玩家 1 下次擴建蓋房也蓋畜舍
    And 玩家 1 放置工人到 farm_expansion
    Then 上次放置應成功
    And 玩家 1 的房間數應為 3
    And 玩家 1 的畜舍數應為 1
    And 玩家 1 應有 1 羊

  Scenario: A129 排在 A167 前面時擴建仍得到羊與小麥
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 farm_expansion
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A129
    And 玩家 1 已打出職業 A167
    And 玩家 1 身上有 7 木與 2 蘆葦
    And 玩家 1 下次擴建蓋房也蓋畜舍
    And 玩家 1 放置工人到 farm_expansion
    Then 上次放置應成功
    And 玩家 1 的房間數應為 3
    And 玩家 1 的畜舍數應為 1
    And 玩家 1 應有 1 羊
    And 玩家 1 應有 1 小麥

  Scenario: 只有 A129 擴建仍連用小麥種子
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 farm_expansion
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A129
    And 玩家 1 身上有 7 木與 2 蘆葦
    And 玩家 1 下次擴建蓋房也蓋畜舍
    And 玩家 1 放置工人到 farm_expansion
    Then 上次放置應成功
    And 玩家 1 應有 1 小麥
    And 玩家 1 應有 0 羊
