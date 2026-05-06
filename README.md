# MTG Precon Scraper

Faz o scraping das listas de decks Commander pré-construídos (Precons) do [TappedOut](https://tappedout.net) e salva localmente.

## O que faz

1. Busca a lista de todos os precons Commander do TappedOut
2. Salva as URLs dos decks em `precons_links.json`
3. Para cada deck, baixa a lista de cartas e salva em `Decks/{CÓDIGO_SET}/{Nome do Deck (CÓDIGO_SET)}.txt`

Cada linha de carta segue o formato:
```
1 Sol Ring (CMD)
```

## Requisitos

```bash
pip install beautifulsoup4
```

## Uso

```bash
python MTG_Scrapy.py
```

Na primeira execução, o arquivo `precons_links.json` é criado automaticamente. Execuções seguintes pulam os decks que já foram baixados.

## Estrutura de saída

```
Decks/
  CMD/
    Mirror Mastery (CMD).txt
    Heavenly Inferno (CMD).txt
  C13/
    Mind Seize (C13).txt
    ...
precons_links.json
```

## Observações

- Entre cada deck é aplicado um intervalo de espera aleatório de 3 a 10 segundos (`time.sleep`) para evitar sobrecarga no servidor e reduzir o risco de bloqueio por excesso de requisições.
- Requisições que falham são tentadas novamente até 5 vezes antes de serem puladas.
- O scraping é permitido pelo `robots.txt` do TappedOut (`Allow: /` para todos os user agents genéricos).
- Os dados das cartas pertencem à Wizards of the Coast. Esta ferramenta é para uso pessoal.
