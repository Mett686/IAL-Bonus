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
10, 50, 100 a 500 znaků. Výchozí počáteční indexy jsou 1 000 až 1 000 000.
Každé měření spustí v dávce dlouhé přibližně 10 ms,
sedm dávek zopakuje a jako výsledek uvede medián času na jedno volání.
Během měření přepisuje stavový řádek; po dokončení vypíše výslednou tabulku
v sekundách včetně poměru zrychlení. Grafy také zobrazují medián v sekundách.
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
  sizes=(1_000, 10_000),
  password_lengths=(10, 50, 100),
  repetitions=7,
  random_seed=42,
):
  print(n, password_length, naive_seconds, optimized_seconds)
```

Funkce `benchmark` vrací seznam čtveřic
`(n, délka_hesla, medián_času_naivní, medián_času_optimalizovaný)` s časy
v sekundách.
`random_seed` umožňuje zopakovat stejnou sadu náhodných vstupů. Samostatné
grafy lze vytvořit funkcí `save_benchmark_graph`; vrací cesty k uloženým
souborům. Pro vlastní použití jsou dostupné také funkce
`generate_random_seed`, `find_substring_naive` a `find_substring_optimized`.

## Řešení a měření

Obě vyhledávací funkce používají stejný seed a 0-based počáteční pozici
(`start=0` označuje první znak). Naivní řešení převádí pozici každého
požadovaného znaku zpět do seedu. Optimalizované řešení využívá hranice
trojúhelníkových bloků a zpracovává souvislé úseky po částech.

Pro každou délku hesla benchmark vygeneruje náhodný seed. Každé `n` z
`DEFAULT_SIZES` se použije přímo jako počáteční pozice (`start = n`); tato
pozice i seed jsou pro obě řešení stejné. Jejich výsledky se nejprve porovnají;
kontrola správnosti ani generování vstupu se do naměřeného času nezapočítávají.
Čas zahrnuje vlastní vyhledávání a vytvoření výsledného řetězce. Optimalizované
řešení nevyžaduje samostatné předzpracování.

Každý graf zobrazuje medián času na volání podle `n` pro jednu délku hesla.
Obě osy používají logaritmické měřítko.

### Asymptotická složitost

Označme `m = len(seed)`, `s = start` a `p = length`. Seed považujeme za pevně
velký a počítáme v RAM modelu, kde operace s indexy stojí `O(1)`.

Naivní řešení postupně vytváří celý řetězec až do indexu `s+p`. Blok číslo
`k` má délku `k+1`; jeho výřez i přidání stojí `O(k+1)`. Po `K` blocích
vznikne řetězec délky `m + Θ(K²)`, takže součet práce nad všemi bloky je
`Θ(K²) = Θ(s+p)`. Jeho časová složitost je tedy **`Θ(s+p)`** a paměťová
složitost včetně vytvořeného řetězce je **`Θ(s+p)`**.

Optimalizované řešení řetězec od začátku nevytváří. Převádí pozice pomocí
trojúhelníkových bloků. Pro `T_k = k(k+1)/2` a
`r = x-m-T_k`, kde `T_k <= x-m < T_(k+1)`, převede index `x` na `2k-r`.
Protože `k = Θ(√x)`, každá úroveň rekurze zmenší velký index přibližně na
odmocninu, takže hloubka je `O(log log(s+p+2))`. Na jedné úrovni zpracuje
nejvýše `p` znaků. Časová složitost je proto v nejhorším případě
**`O(p · (1 + log log(s+p+2)))`**. Paměť včetně mezivýsledků je
**`O(p + log log(s+p+2))`**.

Tato změna dává řešením rozdílnou asymptotickou složitost: naivní varianta
závisí lineárně na celé pozici `s`, zatímco optimalizovaná zpracovává jen
požadovaný výsledek `p` a počet úrovní odvozený od `s`.

## Co doplnit pro odevzdání

- Technickou zprávu nebo prezentaci s popisem problému, zdroji, prostředím,
  odvozením složitostí, grafem a diskuzí výsledků.
- Vedle hlavního měření na náhodných datech také měření na relevantních
  hraničních datech.
- V technické zprávě uvést externí zdroj problému a ověřit, že odkaz uvedený
  výše odpovídá použitému algoritmickému problému.

## Soubory

- `substring_benchmark.py` – obě řešení, generování seedů, měření a grafy.
- `benchmark_<délka>.png` – samostatný graf pro každou měřenou délku hesla.
- `find_src.py`, `find_in_seed.py` – původní implementace.
- `IAL-Bonus-ukol.pdf` – zadání bonusového úkolu.
