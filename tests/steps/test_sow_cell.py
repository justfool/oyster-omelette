"""播種指定角落 BDD 步驟：用領域層驗證「只播指定一格，不自動播滿」。

feature 走的既不是 TUI，所以這裡用 conftest 的 game／回合卡步驟，
只補「第 N 列第 M 格是農田」的 given。
"""

from pytest_bdd import parsers, scenarios, when

from oyster_omelette.farmyard import CellKind

scenarios("sow_own_cell.feature")


@when(parsers.parse("玩家 {number:d} 的第 {row:d} 列第 {col:d} 格是農田"))
def player_cell_is_field(game, number: int, row: int, col: int) -> None:
    player = game.players[number - 1]
    cell = player.farm.cell(row - 1, col - 1)
    cell.kind = CellKind.FIELD
    cell.crop = None
    cell.crop_count = 0
