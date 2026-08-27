from pytest_bdd import parsers, scenarios, then

scenarios("game_log.feature")


def _log_text(entry):
    # game.log 目前是 tuple，之後改 dataclass 也相容
    return entry.text if hasattr(entry, "text") else entry[1]


def _log_player(entry):
    return entry.player_index if hasattr(entry, "player_index") else entry[0]


_last_matched = {"text": None}


@then(parsers.parse('遊戲記錄應包含「{text}」'))
def log_should_include(game, text):
    assert any(text in _log_text(entry) for entry in game.log), game.log
    _last_matched["text"] = text


@then(parsers.parse('「{text}」應為系統列'))
def log_line_should_be_system(game, text):
    hits = [entry for entry in game.log if text in _log_text(entry)]
    assert hits, game.log
    assert _log_player(hits[-1]) == -1


@then("該句應為系統列")
def matched_line_should_be_system(game):
    text = _last_matched["text"]
    hits = [entry for entry in game.log if text and text in _log_text(entry)]
    assert hits, game.log
    assert _log_player(hits[-1]) == -1, game.log
