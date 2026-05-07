import json
import pytest
from unittest.mock import patch
from MTG_Scrapy import scrape_precon_decks_tappedout


def test_set_filter_scrapes_only_matching_set(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = {
        "Set A:": {"code": "CMD", "Deck A (CMD)": "http://tappedout.net/a"},
        "Set B:": {"code": "C13", "Deck B (C13)": "http://tappedout.net/b"},
    }
    (tmp_path / "precons_links.json").write_text(json.dumps(data))
    with patch("MTG_Scrapy.scrape_tappedout_deck") as mock_scrape, \
         patch("MTG_Scrapy.time") as mock_time, \
         patch("MTG_Scrapy.random.randint", return_value=3):
        scrape_precon_decks_tappedout(set_filter="CMD")
    assert mock_scrape.call_count == 1
    assert mock_scrape.call_args[0][1] == "CMD"


def test_deck_filter_scrapes_only_matching_deck(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = {
        "Set A:": {
            "code": "CMD",
            "Deck A (CMD)": "http://tappedout.net/a",
            "Deck B (CMD)": "http://tappedout.net/b",
        }
    }
    (tmp_path / "precons_links.json").write_text(json.dumps(data))
    with patch("MTG_Scrapy.scrape_tappedout_deck") as mock_scrape, \
         patch("MTG_Scrapy.time") as mock_time, \
         patch("MTG_Scrapy.random.randint", return_value=3):
        scrape_precon_decks_tappedout(deck_filter="Deck A (CMD)")
    assert mock_scrape.call_count == 1
    assert mock_scrape.call_args[0][0] == "Deck A (CMD)"


def test_filter_bypasses_skip_check(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = {"Set A:": {"code": "CMD", "Deck A (CMD)": "http://tappedout.net/a"}}
    (tmp_path / "precons_links.json").write_text(json.dumps(data))
    deck_dir = tmp_path / "Decks" / "CMD"
    deck_dir.mkdir(parents=True)
    (deck_dir / "Deck A (CMD).txt").write_text("1 Sol Ring (CMD)")
    with patch("MTG_Scrapy.scrape_tappedout_deck") as mock_scrape, \
         patch("MTG_Scrapy.time") as mock_time, \
         patch("MTG_Scrapy.random.randint", return_value=3):
        scrape_precon_decks_tappedout(set_filter="CMD")
    assert mock_scrape.call_count == 1


def test_no_filter_still_skips_existing(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = {"Set A:": {"code": "CMD", "Deck A (CMD)": "http://tappedout.net/a"}}
    (tmp_path / "precons_links.json").write_text(json.dumps(data))
    deck_dir = tmp_path / "Decks" / "CMD"
    deck_dir.mkdir(parents=True)
    (deck_dir / "Deck A (CMD).txt").write_text("1 Sol Ring (CMD)")
    with patch("MTG_Scrapy.scrape_tappedout_deck") as mock_scrape:
        scrape_precon_decks_tappedout()
    assert mock_scrape.call_count == 0


def test_both_filters_and_logic(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = {
        "Set A:": {"code": "CMD", "Deck A (CMD)": "http://tappedout.net/a", "Deck B (CMD)": "http://tappedout.net/b"},
        "Set B:": {"code": "C13", "Deck A (C13)": "http://tappedout.net/c"},
    }
    (tmp_path / "precons_links.json").write_text(json.dumps(data))
    with patch("MTG_Scrapy.scrape_tappedout_deck") as mock_scrape, \
         patch("MTG_Scrapy.time") as mock_time, \
         patch("MTG_Scrapy.random.randint", return_value=3):
        scrape_precon_decks_tappedout(set_filter="CMD", deck_filter="Deck A (CMD)")
    assert mock_scrape.call_count == 1
    assert mock_scrape.call_args[0][0] == "Deck A (CMD)"
    assert mock_scrape.call_args[0][1] == "CMD"
