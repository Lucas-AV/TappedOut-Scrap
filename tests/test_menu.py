import json
import pytest
from unittest.mock import patch
from menu import do_list_sets, do_list_decks, do_show_deck, do_scrape, run_menu, do_rescrape_set, do_rescrape_deck


def test_do_list_sets(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    data = {
        "Commander decks (2011):": {"code": "CMD", "Mirror Mastery (CMD)": "https://tappedout.net/..."},
    }
    (tmp_path / "precons_links.json").write_text(json.dumps(data))
    do_list_sets()
    captured = capsys.readouterr()
    assert "[CMD] Commander decks (2011):" in captured.out


def test_do_list_sets_missing_file(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    do_list_sets()
    captured = capsys.readouterr()
    assert "Scrape" in captured.out


def test_do_list_decks_all(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    cmd_dir = tmp_path / "Decks" / "CMD"
    cmd_dir.mkdir(parents=True)
    (cmd_dir / "Mirror Mastery (CMD).txt").write_text("1 Sol Ring (CMD)")
    c13_dir = tmp_path / "Decks" / "C13"
    c13_dir.mkdir(parents=True)
    (c13_dir / "Mind Seize (C13).txt").write_text("1 Sol Ring (C13)")
    do_list_decks()
    captured = capsys.readouterr()
    assert "CMD" in captured.out
    assert "Mirror Mastery (CMD)" in captured.out
    assert "C13" in captured.out


def test_do_list_decks_filtered(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    cmd_dir = tmp_path / "Decks" / "CMD"
    cmd_dir.mkdir(parents=True)
    (cmd_dir / "Mirror Mastery (CMD).txt").write_text("1 Sol Ring (CMD)")
    c13_dir = tmp_path / "Decks" / "C13"
    c13_dir.mkdir(parents=True)
    (c13_dir / "Mind Seize (C13).txt").write_text("1 Sol Ring (C13)")
    do_list_decks(set_code="CMD")
    captured = capsys.readouterr()
    assert "Mirror Mastery (CMD)" in captured.out
    assert "Mind Seize" not in captured.out


def test_do_list_decks_missing_folder(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    do_list_decks()
    captured = capsys.readouterr()
    assert "Scrape" in captured.out


def test_do_list_decks_invalid_set(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "Decks" / "CMD").mkdir(parents=True)
    do_list_decks(set_code="INVALID")
    captured = capsys.readouterr()
    assert "não encontrado" in captured.out


def test_do_show_deck(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    deck_dir = tmp_path / "Decks" / "CMD"
    deck_dir.mkdir(parents=True)
    (deck_dir / "Mirror Mastery (CMD).txt").write_text("1 Sol Ring (CMD)\n1 Cultivate (CMD)")
    do_show_deck("Mirror Mastery (CMD)")
    captured = capsys.readouterr()
    assert "1 Sol Ring (CMD)" in captured.out
    assert "1 Cultivate (CMD)" in captured.out


def test_do_show_deck_not_found(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    do_show_deck("Deck Inexistente (CMD)")
    captured = capsys.readouterr()
    assert "não encontrado" in captured.out


def test_do_scrape(monkeypatch):
    with patch("menu.scrape_precon_decks_tappedout") as mock:
        do_scrape(wait_min=5, wait_max=15, max_retries=3)
        mock.assert_called_once_with(wait_min=5, wait_max=15, max_retries=3)


def test_do_scrape_defaults(monkeypatch):
    with patch("menu.scrape_precon_decks_tappedout") as mock:
        do_scrape()
        mock.assert_called_once_with(wait_min=3, wait_max=10, max_retries=5)


def test_run_menu_sair():
    with patch("menu.questionary") as mock_q:
        mock_q.select.return_value.ask.return_value = "Sair"
        run_menu()
        mock_q.select.assert_called_once()


def test_run_menu_listar_sets(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    data = {"Commander decks (2011):": {"code": "CMD", "Mirror Mastery (CMD)": "https://..."}}
    (tmp_path / "precons_links.json").write_text(json.dumps(data))
    responses = iter(["Listar sets", "Sair"])
    with patch("menu.questionary") as mock_q:
        mock_q.select.return_value.ask.side_effect = responses
        run_menu()
    captured = capsys.readouterr()
    assert "[CMD] Commander decks (2011):" in captured.out


def test_do_rescrape_set():
    with patch("menu.scrape_precon_decks_tappedout") as mock:
        do_rescrape_set("CMD")
        mock.assert_called_once_with(set_filter="CMD")


def test_do_rescrape_deck():
    with patch("menu.scrape_precon_decks_tappedout") as mock:
        do_rescrape_deck("Mirror Mastery (CMD)")
        mock.assert_called_once_with(deck_filter="Mirror Mastery (CMD)")


def test_run_menu_rescrape_set(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    responses_select = iter(["Re-scrapar set", "Sair"])
    with patch("menu.questionary") as mock_q, \
         patch("menu.scrape_precon_decks_tappedout") as mock_scrape:
        mock_q.select.return_value.ask.side_effect = responses_select
        mock_q.text.return_value.ask.side_effect = ["CMD"]
        run_menu()
    mock_scrape.assert_called_once_with(set_filter="CMD")


def test_run_menu_rescrape_deck(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    responses_select = iter(["Re-scrapar deck", "Sair"])
    with patch("menu.questionary") as mock_q, \
         patch("menu.scrape_precon_decks_tappedout") as mock_scrape:
        mock_q.select.return_value.ask.side_effect = responses_select
        mock_q.text.return_value.ask.side_effect = ["Mirror Mastery (CMD)"]
        run_menu()
    mock_scrape.assert_called_once_with(deck_filter="Mirror Mastery (CMD)")


def test_run_menu_rescrape_set_cancelled(monkeypatch):
    responses_select = iter(["Re-scrapar set", "Sair"])
    with patch("menu.questionary") as mock_q, \
         patch("menu.scrape_precon_decks_tappedout") as mock_scrape:
        mock_q.select.return_value.ask.side_effect = responses_select
        mock_q.text.return_value.ask.return_value = None
        run_menu()
    mock_scrape.assert_not_called()


def test_run_menu_rescrape_deck_cancelled(monkeypatch):
    responses_select = iter(["Re-scrapar deck", "Sair"])
    with patch("menu.questionary") as mock_q, \
         patch("menu.scrape_precon_decks_tappedout") as mock_scrape:
        mock_q.select.return_value.ask.side_effect = responses_select
        mock_q.text.return_value.ask.return_value = None
        run_menu()
    mock_scrape.assert_not_called()
