import json
from pathlib import Path
from MTG_Scrapy import scrape_precon_decks_tappedout
import questionary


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


MENU_OPTIONS = [
    "Scrape todos os precons",
    "Listar sets",
    "Listar decks",
    "Ver deck",
    "Sair",
]


def run_menu():
    while True:
        choice = questionary.select(
            "MTG Precon Scraper",
            choices=MENU_OPTIONS,
        ).ask()
        if choice == "Sair" or choice is None:
            break
        if choice == "Scrape todos os precons":
            wait_min = questionary.text("Wait min", default="3").ask()
            wait_max = questionary.text("Wait max", default="10").ask()
            retries = questionary.text("Retries", default="5").ask()
            do_scrape(wait_min=int(wait_min), wait_max=int(wait_max), max_retries=int(retries))
        elif choice == "Listar sets":
            do_list_sets()
        elif choice == "Listar decks":
            set_code = questionary.text("Filtrar por set (Enter para todos)").ask().strip()
            do_list_decks(set_code=set_code)
        elif choice == "Ver deck":
            deck_name = questionary.text("Nome do deck").ask().strip()
            do_show_deck(deck_name)


if __name__ == "__main__":
    run_menu()
