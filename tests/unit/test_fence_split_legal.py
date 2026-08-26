"""圍籬選格：已圍牧場內部格子也要標亮，才能用空白鍵分割。"""

from oyster_omelette.game import Game
from oyster_omelette.pastures import enclose_pasture_at
from oyster_omelette.tui.farm_view import legal_cells_for


def test_fence_legal_cells_include_existing_pasture_interior():
    game = Game.setup(1)
    player = game.players[0]
    # 先手動圍出 2×2（第 0~1 列、第 1~2 行）
    for row, col in ((0, 1), (0, 2), (1, 1), (1, 2)):
        assert enclose_pasture_at(player.farm, row, col) > 0
    legal = legal_cells_for(player, "fences")
    assert {(0, 1), (0, 2), (1, 1), (1, 2)} <= legal
    # 貼著牧場的空地仍可圈
    assert (2, 1) in legal
    # 離牧場遠又沒貼著房子的空地不該亮
    assert (2, 4) not in legal
