import json
from pathlib import Path
from MTG_Scrapy import scrape_precon_decks_tappedout


def do_scrape(wait_min: int = 3, wait_max: int = 10, max_retries: int = 5):
    scrape_precon_decks_tappedout(wait_min=wait_min, wait_max=wait_max, max_retries=max_retries)


def do_list_sets():
    if not Path("precons_links.json").exists():
        print("Arquivo não encontrado. Execute 'Scrape' primeiro.")
        return
    with open("precons_links.json") as f:
        data = json.load(f)
    for set_name, info in data.items():
        print(f"[{info['code']}] {set_name}")


def do_list_decks(set_code: str = ""):
    decks_path = Path("Decks")
    if not decks_path.exists():
        print("Arquivo não encontrado. Execute 'Scrape' primeiro.")
        return
    if set_code and not (decks_path / set_code).is_dir():
        print(f"Set '{set_code}' não encontrado em Decks/.")
        return
    folders = [decks_path / set_code] if set_code else sorted(decks_path.iterdir())
    for folder in folders:
        if folder.is_dir():
            print(folder.name)
            for deck_file in sorted(folder.iterdir()):
                print(f"  {deck_file.stem}")


def do_show_deck(deck_name: str):
    code = deck_name.split(" (")[-1].removesuffix(")")
    deck_path = Path("Decks", code, deck_name + ".txt")
    if not deck_path.exists():
        print(f"Deck '{deck_name}' não encontrado. Execute 'Scrape' primeiro.")
        return
    print(deck_path.read_text())
