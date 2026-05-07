from urllib.request import urlopen, Request
import time, json, random
from pathlib import Path
from bs4 import BeautifulSoup

SOURCES = {
    "tappedout": "https://tappedout.net/mtg-decks/list-of-commander-precons/"
}


def get_bs(link):
    req = Request(link, headers={'User-Agent': 'Mozilla/5.0'})
    webpage = urlopen(req).read()
    return BeautifulSoup(webpage, 'html.parser')


def save_json(data, filename):
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)


def scrape_precon_links_tappedout(link):
    bs = get_bs(link)
    box = bs.find("h1", string="LIST OF COMMANDER PRECONS").parent
    panels = box.find_all("div", class_="panel panel-default")

    decks_urls = {}
    for panel in panels:
        set_name = panel.find("div", class_="panel-heading").text.strip()
        decks_urls[set_name] = {}

        links = panel.find("div", class_="panel-body").find_all("a")
        for anchor in links:
            name = anchor.attrs['title'].removeprefix("mtg decks - ")
            url = f"https://tappedout.net{anchor.attrs['href']}"
            code = name.split(" (")[-1].removesuffix(")")
            if "code" not in decks_urls[set_name]:
                decks_urls[set_name]["code"] = code
            decks_urls[set_name][name] = url

    save_json(decks_urls, "precons_links.json")
    return decks_urls


def save_deck(decklist, deck_name, deck_set):
    deck_dir = Path("Decks", deck_set)
    deck_dir.mkdir(parents=True, exist_ok=True)
    with open(deck_dir / (deck_name + ".txt"), "w") as f:
        f.write("\n".join(decklist))


def scrape_tappedout_deck(deck_name, deck_set, deck_url):
    bs = get_bs(deck_url)
    boardlist = bs.find("div", class_="board-container").find_all("li", class_="member")

    decklist = []
    for item in boardlist:
        card = item.find('a')
        quantity = card.text.strip().removesuffix('x')
        decklist.append(f"{quantity} {card.attrs['data-name']} ({deck_set})")

    save_deck(decklist, deck_name, deck_set)
    for line in decklist:
        print(line)

    return decklist


def scrape_precon_decks_tappedout(
    wait_min: int = 3,
    wait_max: int = 10,
    max_retries: int = 5,
    set_filter: str = "",
    deck_filter: str = "",
):
    if not Path("precons_links.json").exists():
        json_decks = scrape_precon_links_tappedout(SOURCES["tappedout"])
    else:
        with open("precons_links.json", "r") as f:
            json_decks = json.load(f)

    is_filtered = bool(set_filter or deck_filter)

    for deck_set in json_decks:
        code = json_decks[deck_set]["code"]
        if set_filter and code != set_filter:
            continue
        for deck_name in [k for k in json_decks[deck_set] if k != "code"]:
            if deck_filter and deck_name != deck_filter:
                continue
            print(f"Scraping {deck_name}...")
            deck_url = json_decks[deck_set][deck_name]

            deck_path = Path("Decks", code, deck_name + ".txt")
            if not is_filtered and deck_path.exists() and deck_path.stat().st_size > 0:
                print(f"{deck_name} already scraped, skipping...")
                continue

            for attempt in range(max_retries):
                try:
                    scrape_tappedout_deck(deck_name, code, deck_url)
                    wait = random.randint(wait_min, wait_max)
                    print(f"Waiting {wait}s before next request...")
                    time.sleep(wait)
                    break
                except Exception as e:
                    print(f"Error scraping {deck_name} (attempt {attempt + 1}): {e}")


if __name__ == "__main__":
    scrape_precon_decks_tappedout()
