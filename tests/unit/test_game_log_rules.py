"""遊戲記錄：誰做了什麼，一行一筆記進 game.log。"""

from oyster_omelette.cards import card_name, play_minor, play_occupation
from oyster_omelette.game import Game
from oyster_omelette.game_log import LogEntry, plain_game_log, record_log


def _work_game(*round_cards: str) -> Game:
    cards = list(round_cards) + ["forest"] * 14
    game = Game.setup(2, round_cards=cards)
    game.prepare_round()
    return game


def _texts(game: Game) -> list[str]:
    return [entry.text for entry in game.log]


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
    record_log(None, 0, "沒有局")
    assert game.log == []


def test_record_log_system_row_is_written():
    game = Game.setup(2)
    record_log(game, -1, "—— 第 1 回合 ——")
    assert game.log == [LogEntry(-1, "—— 第 1 回合 ——")]


def test_plain_game_log_has_player_prefix_without_markup():
    """存檔用純文字：系統列原樣、玩家列加 P1，不要 Rich 色碼。"""
    log = [
        LogEntry(-1, "—— 第 1 回合 ——"),
        LogEntry(0, "玩家1 → 森林"),
        LogEntry(1, "玩家2 → 黏土坑"),
    ]
    text = plain_game_log(log)
    assert "—— 第 1 回合 ——" in text
    assert "P1 玩家1 → 森林" in text
    assert "P2 玩家2 → 黏土坑" in text
    assert "[" not in text


def test_prepare_round_records_round_title_and_revealed_card():
    game = Game.setup(2, round_cards=["fences", "forest", "forest", "forest", "forest"])
    game.prepare_round()
    texts = _texts(game)
    assert "—— 第 1 回合 ——" in texts
    assert any("翻開「建造柵欄」" == text for text in texts)
    owners = [
        entry.player_index
        for entry in game.log
        if "第 1 回合" in entry.text or "翻開" in entry.text
    ]
    assert owners and all(owner == -1 for owner in owners)


def test_harvest_records_title_and_begging():
    game = Game.setup(1)  # 單人開局 0 食，收成一定吃不飽
    game.round = 4
    game.work_phase = False
    game.harvested = False
    game.harvest()
    texts = _texts(game)
    assert "—— 收成 ——" in texts
    assert any("乞討" in text for text in texts)
    title_owner = next(entry.player_index for entry in game.log if entry.text == "—— 收成 ——")
    assert title_owner == -1


def test_harvest_records_joinery_convert():
    """木工坊收成換食要寫進記錄，摘要才看得到。"""
    game = Game.setup(1)
    game.round = 4
    game.work_phase = False
    game.harvested = False
    player = game.players[0]
    player.majors = ["joinery"]
    player.wood = 2
    player.food = 4
    game.harvest()
    texts = _texts(game)
    assert any("工坊" in text and "木頭" in text and "食物" in text for text in texts)


def test_harvest_records_feeding_when_fed():
    game = Game.setup(2)
    game.round = 4
    game.work_phase = False
    game.harvested = False
    game.players[0].food = 4  # 1 人 2 食：餵得飽也要有餵食行
    game.harvest()
    assert any("餵食" in text for text in _texts(game))


def test_plow_records_plowed_field():
    game = _work_game("farmland")
    game.god_mode = True
    result = game.place_worker(0, "farmland")
    assert result.ok
    assert any("犁了" in text for text in _texts(game))


def test_take_major_records_build():
    game = _work_game("major_or_minor")
    game.god_mode = True
    game.major_supply = ["fireplace_2"]
    game.players[0].clay = 2
    result = game.place_worker(0, "major_or_minor")
    assert result.ok
    assert any("蓋了主要發展" in text for text in _texts(game))


def test_bake_records_bread():
    game = _work_game("sow_and_or_bake")
    game.god_mode = True
    game.players[0].has_fireplace = True  # 有火爐才能烤
    game.players[0].grain = 2
    result = game.place_worker(0, "sow_and_or_bake")
    assert result.ok
    assert any("烤麵包" in text for text in _texts(game))


def test_take_sheep_records_which_cell():
    from oyster_omelette.pastures import enclose_one_pasture

    game = _work_game("sheep")
    enclose_one_pasture(game.players[0].farm)
    assert game.place_worker(0, "sheep").ok
    texts = _texts(game)
    assert any("關了" in text and "綿羊" in text and "第1列第2格" in text for text in texts)


def test_place_cell_is_named_in_the_log():
    from oyster_omelette.animals import house_animals
    from oyster_omelette.pastures import enclose_one_pasture, find_pastures

    game = Game.setup(1)
    player = game.players[0]
    player._game = game
    enclose_one_pasture(player.farm)
    enclose_one_pasture(player.farm)
    groups = find_pastures(player.farm)
    chosen = next(iter(groups[1]))
    house_animals(player, "sheep", 2, place=chosen)
    row, col = chosen
    texts = _texts(game)
    assert any(
        "關了" in text and "綿羊" in text and f"第{row + 1}列第{col + 1}格" in text
        for text in texts
    )


def test_breeding_records_which_cell():
    from oyster_omelette.pastures import enclose_shape

    game = Game.setup(1)
    player = game.players[0]
    enclose_shape(player.farm, {(0, 1), (0, 2)})
    player.sheep = 2
    player.food = 10
    game.round = 4
    game.work_phase = False
    game.harvest()
    texts = _texts(game)
    assert any("繁殖" in text and "綿羊" in text and "格" in text for text in texts)


def test_sow_records_seeds():
    game = Game.setup(
        2, round_cards=["farmland", "sow_and_or_bake"] + ["forest"] * 12, god_mode=True
    )
    game.prepare_round()
    game.players[0].grain = 2
    assert game.place_worker(0, "farmland").ok  # 先犁出田
    game.return_home(force=True)
    game.prepare_round()
    assert game.place_worker(0, "sow_and_or_bake").ok  # 有空田、有小麥：播種
    assert any("播種" in text for text in _texts(game))
