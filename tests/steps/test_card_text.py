"""卡牌說明中英雙語：翻譯資料檔的存取。"""

import pytest
from pytest_bdd import given, scenarios, then, when

from oyster_omelette.card_text import card_text

scenarios("card_text.feature")


@pytest.fixture
def ctx() -> dict:
    return {}


@given("基本盒卡 A016（夯土）")
def given_a016(ctx):
    ctx["card_id"] = "A016"


@given("基本盒卡 A090（扶犁人）")
def given_a090(ctx):
    ctx["card_id"] = "A090"


@given("一張還沒有翻譯資料的卡 A063（荷蘭風車）")
def given_no_translation(ctx):
    ctx["card_id"] = "A063"


@when("讀取該卡的中文說明")
def when_read_zh(ctx):
    ctx["text"] = card_text(ctx["card_id"], "zh")


@when("讀取該卡的英文說明")
def when_read_en(ctx):
    ctx["text"] = card_text(ctx["card_id"], "en")


@when("依中文與英文各取一次說明")
def when_read_both(ctx):
    ctx["zh"] = card_text(ctx["card_id"], "zh")
    ctx["en"] = card_text(ctx["card_id"], "en")


@then("中文說明應為「當你打出此卡時，立即獲得1塊磚頭。當你建造柵欄時，可以支付磚頭來替代木頭。」")
def then_zh_a016(ctx):
    assert ctx["text"] == "當你打出此卡時，立即獲得1塊磚頭。當你建造柵欄時，可以支付磚頭來替代木頭。"


@then("英文說明應為「When you play this card, you immediately get 1 clay. You can use clay instead of wood to build fences.」")
def then_en_a016(ctx):
    assert ctx["text"] == "When you play this card, you immediately get 1 clay. You can use clay instead of wood to build fences."


@then("說明應為空字串")
def then_empty(ctx):
    assert ctx["text"] == ""


@then("中文與英文說明皆非空且互不相同")
def then_both_nonempty_distinct(ctx):
    assert ctx["zh"]
    assert ctx["en"]
    assert ctx["zh"] != ctx["en"]
