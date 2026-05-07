from typer.testing import CliRunner
from unittest.mock import patch
from cli import app
import json

runner = CliRunner()


def test_scrape_default_params():
    with patch("cli.scrape_precon_decks_tappedout") as mock:
        result = runner.invoke(app, ["scrape"])
        mock.assert_called_once_with(wait_min=3, wait_max=10, max_retries=5, set_filter="", deck_filter="")
        assert result.exit_code == 0


def test_scrape_custom_params():
    with patch("cli.scrape_precon_decks_tappedout") as mock:
        result = runner.invoke(app, ["scrape", "--wait-min", "5", "--wait-max", "15", "--retries", "3"])
        mock.assert_called_once_with(wait_min=5, wait_max=15, max_retries=3, set_filter="", deck_filter="")
        assert result.exit_code == 0


def test_list_sets(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = {
        "Commander decks (2011):": {"code": "CMD", "Mirror Mastery (CMD)": "https://tappedout.net/..."},
        "Commander 2013 decks (2013):": {"code": "C13", "Mind Seize (C13)": "https://tappedout.net/..."},
    }
    (tmp_path / "precons_links.json").write_text(json.dumps(data))
    result = runner.invoke(app, ["list", "sets"])
    assert result.exit_code == 0
    assert "[CMD] Commander decks (2011):" in result.output
    assert "[C13] Commander 2013 decks (2013):" in result.output


def test_list_sets_missing_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(app, ["list", "sets"])
    assert result.exit_code == 1
    assert "precons_links.json not found" in result.output


def test_list_decks_all(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cmd_dir = tmp_path / "Decks" / "CMD"
    cmd_dir.mkdir(parents=True)
    (cmd_dir / "Mirror Mastery (CMD).txt").write_text("1 Sol Ring (CMD)")
    c13_dir = tmp_path / "Decks" / "C13"
    c13_dir.mkdir(parents=True)
    (c13_dir / "Mind Seize (C13).txt").write_text("1 Sol Ring (C13)")
    result = runner.invoke(app, ["list", "decks"])
    assert result.exit_code == 0
    assert "CMD\n" in result.output
    assert "Mirror Mastery (CMD)" in result.output
    assert "C13\n" in result.output
    assert "Mind Seize (C13)" in result.output


def test_list_decks_filtered(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cmd_dir = tmp_path / "Decks" / "CMD"
    cmd_dir.mkdir(parents=True)
    (cmd_dir / "Mirror Mastery (CMD).txt").write_text("1 Sol Ring (CMD)")
    c13_dir = tmp_path / "Decks" / "C13"
    c13_dir.mkdir(parents=True)
    (c13_dir / "Mind Seize (C13).txt").write_text("1 Sol Ring (C13)")
    result = runner.invoke(app, ["list", "decks", "--set", "CMD"])
    assert result.exit_code == 0
    assert "Mirror Mastery (CMD)" in result.output
    assert "Mind Seize" not in result.output


def test_list_decks_missing_folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(app, ["list", "decks"])
    assert result.exit_code == 1
    assert "No decks found" in result.output


def test_list_decks_invalid_set(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "Decks" / "CMD").mkdir(parents=True)
    result = runner.invoke(app, ["list", "decks", "--set", "INVALID"])
    assert result.exit_code == 1
    assert "not found" in result.output


def test_show_deck(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    deck_dir = tmp_path / "Decks" / "CMD"
    deck_dir.mkdir(parents=True)
    content = "1 Sol Ring (CMD)\n1 Cultivate (CMD)"
    (deck_dir / "Mirror Mastery (CMD).txt").write_text(content)
    result = runner.invoke(app, ["show", "Mirror Mastery (CMD)"])
    assert result.exit_code == 0
    assert "1 Sol Ring (CMD)" in result.output
    assert "1 Cultivate (CMD)" in result.output


def test_show_deck_not_found(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(app, ["show", "Deck Inexistente (CMD)"])
    assert result.exit_code == 1
    assert "not found" in result.output


def test_menu_command():
    with patch("cli.run_menu") as mock_menu:
        result = runner.invoke(app, ["menu"])
        mock_menu.assert_called_once()
        assert result.exit_code == 0


def test_scrape_with_set_filter():
    with patch("cli.scrape_precon_decks_tappedout") as mock:
        result = runner.invoke(app, ["scrape", "--set", "CMD"])
        mock.assert_called_once_with(wait_min=3, wait_max=10, max_retries=5, set_filter="CMD", deck_filter="")
        assert result.exit_code == 0


def test_scrape_with_deck_filter():
    with patch("cli.scrape_precon_decks_tappedout") as mock:
        result = runner.invoke(app, ["scrape", "--deck", "Mirror Mastery (CMD)"])
        mock.assert_called_once_with(wait_min=3, wait_max=10, max_retries=5, set_filter="", deck_filter="Mirror Mastery (CMD)")
        assert result.exit_code == 0


def test_scrape_with_both_filters():
    with patch("cli.scrape_precon_decks_tappedout") as mock:
        result = runner.invoke(app, ["scrape", "--set", "CMD", "--deck", "Mirror Mastery (CMD)"])
        mock.assert_called_once_with(wait_min=3, wait_max=10, max_retries=5, set_filter="CMD", deck_filter="Mirror Mastery (CMD)")
        assert result.exit_code == 0
