"""B091 耕地助手。共用步驟在 conftest.py。"""

from pytest_bdd import parsers, scenarios, when

scenarios("b091_plow.feature")


@when(parsers.parse("玩家 {number:d} 下次日工犁在第 {row:d} 列第 {col:d} 格"))
def queue_day_laborer_plow(last_place: dict, number: int, row: int, col: int) -> None:
    del number
    from oyster_omelette.picks import FieldPicks

    last_place["picks"] = FieldPicks(plow_cell=(row - 1, col - 1))


@when(parsers.parse("玩家 {number:d} 下次日工不犁田"))
def queue_day_laborer_no_plow(last_place: dict, number: int) -> None:
    del number
    from oyster_omelette.picks import FieldPicks

    last_place["picks"] = FieldPicks(plow=False)
