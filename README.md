# Hledání podřetězce v implicitně generovaném řetězci

Projekt porovnává dva způsoby získání podřetězce z řetězce tvořeného počátečním
seedem a navazujícími bloky. Každý další blok je obrácený výřez již vytvořeného
řetězce; délky bloků rostou po jedné. Seed musí mít alespoň dva znaky.
https://adventofcode.com/2026/day/8

## Spuštění

Je potřeba Python 3.10 nebo novější a knihovna Matplotlib:

```sh
python3 -m pip install matplotlib
python3 substring_benchmark.py
```

Skript změří všechny počáteční indexy z `DEFAULT_SIZES` pro délky hesla
10, 50, 100 a 500 znaků. Výchozí počáteční indexy jsou 1 000, 2 500, 5 000,
10 000, 25 000, 50 000, 100 000, 250 000, 500 000 a 1 000 000.
Každé měření spustí v dávce dlouhé přibližně 10 ms,
sedm dávek zopakuje a jako výsledek uvede aritmetický průměr času na jedno volání.
Během měření přepisuje stavový řádek; po dokončení vypíše výslednou tabulku
v sekundách včetně poměru zrychlení. Grafy také zobrazují průměr v sekundách.
Pro každou délku hesla uloží samostatný graf vedle
skriptu, například `benchmark_10.png` nebo `benchmark_500.png`. Každý graf
porovnává obě řešení. Počet opakování, počáteční indexy, délky hesla i náhodný
seed lze změnit předáním parametrů funkci `benchmark`:

Výchozí `random_seed=42` zajišťuje stejné testovací vstupy při opakovaném
spuštění; lze jej změnit nebo nastavit na `None`. Krátké funkce se měří dávkově,
aby režie časovače a jednorázové výkyvy systému měly menší vliv na výsledek.

```python
from substring_benchmark import benchmark

for n, password_length, naive_seconds, optimized_seconds in benchmark(
  sizes=(
    1_000, 2_500, 5_000, 10_000, 25_000,
    50_000, 100_000, 250_000, 500_000, 1_000_000,
  ),
  password_lengths=(10, 50, 100, 500),
  repetitions=7,
  random_seed=42,
):
  print(n, password_length, naive_seconds, optimized_seconds)
```

Funkce `benchmark` vrací seznam čtveřic
`(n, délka_hesla, průměr_času_naivní, průměr_času_optimalizovaný)` s časy
v sekundách.
`random_seed` umožňuje zopakovat stejnou sadu náhodných vstupů. Samostatné
grafy lze vytvořit funkcí `save_benchmark_graph`; vrací cesty k uloženým
souborům. Pro vlastní použití jsou dostupné také funkce
`generate_random_seed`, `find_substring_naive` a `find_substring_optimized`.


## Soubory

- `substring_benchmark.py` – obě řešení, generování seedů, měření a grafy.
- `IAL-Bonus-ukol.pdf` – zadání bonusového úkolu.
- `zprava.tex` – zdrojový soubor technické zprávy.
- `IAL_Bonus.pdf` – technická zpráva ve formátu PDF.
