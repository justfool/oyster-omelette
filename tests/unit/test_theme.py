"""畫面主題：沒指定就用 default，可換成文字或自訂 JSON。"""

from oyster_omelette.theme import DEFAULT_ICONS, DEFAULT_THEME, builtin_theme_file, load_theme


def test_no_spec_uses_default_theme(monkeypatch):
    monkeypatch.delenv("OYSTER_THEME", raising=False)
    theme = load_theme()
    assert theme.name == "default"
    assert theme.icon("wood") == DEFAULT_THEME.icon("wood")
    assert theme.icon("wood_room") == "🏠"
    assert theme.icon("forest") == "🌲"


def test_emoji_is_alias_of_default():
    theme = load_theme("emoji")
    assert theme.name == "default"
    assert theme.icon("wood") == DEFAULT_THEME.icon("wood")
    assert theme.icon("sheep") == "🐑"


def test_text_theme_keeps_chinese_words():
    theme = load_theme("text")
    assert theme.icon("wood") == "木"
    assert theme.icon("wood_room") == "屋"
    assert theme.space_caption("forest") == "森林"


def test_unknown_theme_name_falls_back_to_default():
    theme = load_theme("沒有這個主題")
    assert theme.name == "default"
    assert theme.icon("wood") == DEFAULT_THEME.icon("wood")


def test_default_theme_file_matches_builtin():
    path = builtin_theme_file()
    assert path.is_file()
    loaded = load_theme(str(path))
    assert loaded.icon("wood") == DEFAULT_THEME.icon("wood")
    assert loaded.icon("forest") == DEFAULT_THEME.icon("forest")
    assert loaded.icon("wood_room") == DEFAULT_THEME.icon("wood_room")


def test_load_theme_reads_env(monkeypatch):
    monkeypatch.setenv("OYSTER_THEME", "text")
    assert load_theme().name == "text"


def test_json_theme_overlays_a_base(tmp_path):
    path = tmp_path / "mine.json"
    path.write_text(
        '{"name": "mine", "base": "text", "icons": {"wood": "W"}}',
        encoding="utf-8",
    )
    theme = load_theme(str(path))
    assert theme.name == "mine"
    assert theme.icon("wood") == "W"
    assert theme.icon("clay") == "磚"


def test_space_caption_puts_emoji_before_chinese_name():
    theme = load_theme("emoji")
    caption = theme.space_caption("forest")
    assert caption.startswith("🌲")
    assert "森林" in caption


def test_text_theme_does_not_prefix_resource_words_on_spaces():
    theme = load_theme("text")
    assert theme.space_caption("sheep") == "羊市場"
    assert theme.space_caption("forest") == "森林"


def test_default_theme_has_worker_and_face_down_icons():
    theme = load_theme()
    assert theme.icon("worker_1") == "🔵"
    assert theme.icon("worker_2") == "🔴"
    assert theme.icon("worker_3") == "🟢"
    assert theme.icon("worker_4") == "🟡"
    for player in range(1, 5):
        assert "\u200d" not in theme.icon(f"worker_{player}")
    assert theme.icon("face_down") == "🂠"
    assert theme.icon("fences") == "🚧"
    assert theme.icon("fences") != theme.icon("wood")


def test_text_theme_has_worker_and_face_down_words():
    theme = load_theme("text")
    assert theme.icon("worker_1") == "工1"
    assert theme.icon("worker_2") == "工2"
    assert theme.icon("face_down") == "蓋"


def test_default_json_includes_worker_icons():
    loaded = load_theme(str(builtin_theme_file()))
    assert loaded.icon("worker_1") == DEFAULT_THEME.icon("worker_1")
    assert loaded.icon("face_down") == DEFAULT_THEME.icon("face_down")


def test_no_emoji_uses_fe0f_or_zwj():
    """含 U+FE0F／ZWJ 的 emoji 在部分終端機會被算成超寬，弄壞固定寬框線。"""
    for key, icon in DEFAULT_ICONS.items():
        assert "\ufe0f" not in icon, f"{key} 帶 FE0F 變異選擇器"
        assert "\u200d" not in icon, f"{key} 帶 ZWJ"
    # 重點：發展技術等原超寬對象現在都是穩定 2 欄、無 FE0F
    assert "major_or_minor" in DEFAULT_ICONS
    assert "\ufe0f" not in DEFAULT_ICONS["major_or_minor"]
