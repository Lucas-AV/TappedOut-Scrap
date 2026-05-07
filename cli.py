import typer
import json
from pathlib import Path
from MTG_Scrapy import scrape_precon_decks_tappedout
from menu import run_menu

app = typer.Typer()
list_app = typer.Typer()
app.add_typer(list_app, name="list")


@app.command()
def scrape(
    wait_min: int = typer.Option(3, "--wait-min", help="Tempo mínimo de espera entre requests (segundos)"),
    wait_max: int = typer.Option(10, "--wait-max", help="Tempo máximo de espera entre requests (segundos)"),
    retries: int = typer.Option(5, "--retries", help="Número máximo de tentativas por deck"),
    set_code: str = typer.Option("", "--set", help="Re-scrapar apenas este set (ex: CMD)"),
    deck_name: str = typer.Option("", "--deck", help="Re-scrapar apenas este deck (ex: 'Mirror Mastery (CMD)')"),
):
    scrape_precon_decks_tappedout(wait_min=wait_min, wait_max=wait_max, max_retries=retries, set_filter=set_code, deck_filter=deck_name)


@list_app.command("sets")
def list_sets():
    if not Path("precons_links.json").exists():
        typer.echo("precons_links.json not found. Run 'scrape' first.")
        raise typer.Exit(1)
    with open("precons_links.json") as f:
        data = json.load(f)
    for set_name, info in data.items():
        typer.echo(f"[{info['code']}] {set_name}")


@list_app.command("decks")
def list_decks(set_code: str = typer.Option(None, "--set", help="Filtrar por código do set (ex: CMD)")):
    decks_path = Path("Decks")
    if not decks_path.exists():
        typer.echo("No decks found. Run 'scrape' first.")
        raise typer.Exit(1)
    if set_code and not (decks_path / set_code).is_dir():
        typer.echo(f"Set '{set_code}' not found in Decks/.")
        raise typer.Exit(1)
    folders = [decks_path / set_code] if set_code else sorted(decks_path.iterdir())
    for folder in folders:
        if folder.is_dir():
            typer.echo(folder.name)
            for deck_file in sorted(folder.iterdir()):
                typer.echo(f"  {deck_file.stem}")


@app.command()
def show(deck_name: str = typer.Argument(..., help="Nome do deck (ex: 'Mirror Mastery (CMD)')")):
    code = deck_name.split(" (")[-1].removesuffix(")")
    deck_path = Path("Decks", code, deck_name + ".txt")
    if not deck_path.exists():
        typer.echo(f"Deck '{deck_name}' not found. Run 'scrape' first.")
        raise typer.Exit(1)
    typer.echo(deck_path.read_text())


@app.command()
def menu():
    run_menu()


if __name__ == "__main__":
    app()
