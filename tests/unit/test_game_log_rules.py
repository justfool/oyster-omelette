"""遊戲記錄：誰做了什麼，一行一筆記進 game.log。"""

from oyster_omelette.cards import card_name, play_minor, play_occupation
from oyster_omelette.game import Game
from oyster_omelette.game_log import record_log


def _work_game(*round_cards: str) -> Game:
    cards = list(round_cards) + ["forest"] * 12
    game = Game.setup(2, round_cards=cards)
    game.prepare_round()
    return game


def _texts(game: Game) -> list[str]:
    return [text for _, text in game.log]


def test_place_worker_records_player_number_and_space_name():
    game = _work_game()
    result = game.place_worker(0, "forest")
    assert result.ok
    assert any("玩家1" in text and "森林" in text for text in _texts(game))


def test_resource_gain_recorded_after_resolve():
    game = _work_game()
    game.place_worker(0, "forest")
    assert any("木頭" in text for text in _texts(game))


def test_played_occupation_records_id_and_name():
    game = _work_game()
    player = game.players[0]
    card_id = player.occupations_hand[0]
    play_occupation(player, card_id, game)
    texts = _texts(game)
    assert any(card_id in text and card_name(card_id) in text for text in texts)


def test_played_minor_records_id_and_name():
    game = _work_game()
    player = game.players[0]
    card_id = player.minors_hand[0]
    play_minor(player, card_id, game)
    texts = _texts(game)
    assert any(card_id in text and card_name(card_id) in text for text in texts)


def test_family_growth_recorded():
    game = _work_game("family_growth")
    game.god_mode = True
    result = game.place_worker(0, "family_growth")
    assert result.ok
    assert any("生" in text for text in _texts(game))


def test_renovate_recorded():
    game = _work_game("renovation")
    game.god_mode = True
    game.players[0].reed = 1
    game.players[0].clay = 1
    result = game.place_worker(0, "renovation")
    assert result.ok
    assert any("翻修" in text for text in _texts(game))


def test_fence_recorded():
    game = _work_game("fences")
    game.god_mode = True
    game.players[0].wood = 6
    result = game.place_worker(0, "fences")
    assert result.ok
    assert any("圍" in text for text in _texts(game))


def test_harvest_records_feeding_result():
    game = Game.setup(1)  # 單人開局 0 食，收成一定吃不飽
    game.round = 4
    game.work_phase = False
    game.harvested = False
    game.harvest()
    assert any("乞討" in text for text in _texts(game))


def test_no_actions_means_empty_log():
    game = Game.setup(2)
    assert game.log == []


def test_record_log_with_bad_index_is_ignored_not_crash():
    game = Game.setup(2)
    record_log(game, 99, "不存在")
    record_log(game, -1, "負的")
    record_log(None, 0, "沒有局")
    assert game.log == []
