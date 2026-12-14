# Hledání podřetězce v implicitně generovaném řetězci

Projekt porovnává dva způsoby získání podřetězce z řetězce tvořeného počátečním
seedem a navazujícími bloky. Každý další blok je obrácený výřez již vytvořeného
řetězce; délky bloků rostou po jedné. Seed musí mít alespoň dva znaky.
https://adventofcode.com/2026/day/8

## Spuštění

Je potřeba Python 3.10 nebo novější a knihovna Matplotlib:

```sh
python3 -m pip install -r requirements.txt
python3 substring_benchmark.py
```

Skript změří všechny počáteční indexy z `DEFAULT_SIZES` pro délky hesla
5, 10, 25, 50, 100, 500 a 1000 znaků. Každý případ zopakuje stokrát.
Během měření přepisuje stavový řádek; po dokončení vypíše výslednou tabulku
včetně poměru zrychlení. Pro každou délku hesla uloží samostatný graf vedle
skriptu, například `benchmark_10.png` nebo `benchmark_1000.png`. Každý graf
porovnává obě řešení. Počet opakování, počáteční indexy, délky hesla i náhodný
seed lze změnit předáním parametrů funkci `benchmark`:

```python
from substring_benchmark import benchmark

for n, password_length, naive_seconds, optimized_seconds in benchmark(
  sizes=(100_000, 1_000_000),
  password_lengths=(10, 50, 100),
  repetitions=5,
  random_seed=42,
):
  print(n, password_length, naive_seconds, optimized_seconds)
```

Funkce `benchmark` vrací seznam čtveřic
`(n, délka_hesla, průměrný_čas_naivní, průměrný_čas_optimalizovaný)`.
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

Každý graf zobrazuje průměrný čas obou řešení podle `n` pro jednu délku hesla.
Obě osy používají logaritmické měřítko.

### Asymptotická složitost

Označme `m = len(seed)`, `s = start` a `p = length`. Předpokládáme pevnou
délku seedu a RAM model, ve kterém jsou operace s celými čísly konstantní.
Pro pozici `x` algoritmus najde `k`, pro které
`T_k <= x - m < T_(k+1)`, kde `T_k = k(k+1)/2`. Položíme-li
`r = x - m - T_k`, převod pozice v obou řešeních ji změní na `2k - r`.
Protože `k = Θ(√x)`, jedna iterace zmenší velkou pozici přibližně na její
odmocninu. Počet takových převodů do seedu je tedy `Θ(log log x)`.

Naivní řešení provede převod zvlášť pro každý z `p` znaků na pozicích
`s, ..., s+p-1`. Jeho čas je
`Θ(p + Σ F_m(s+i))`, kde `F_m(x)` je počet převodů pozice `x` do seedu.
V nejhorším případě je to
`Θ(p · (1 + log log(s+p+2)))`; pokud celý výsledek leží přímo v seedu,
čas je `Θ(p)`. Paměť včetně výsledku je `Θ(p)`.

Optimalizované řešení zpracovává souvislé úseky po blocích. Na jedné úrovni
rekurze rozdělí nejvýše `p` znaků mezi dílčí úseky a počet úrovní je
`O(log log(s+p+2))`, protože indexy se při převodu zmenšují stejným způsobem.
Jeho nejhorší časová složitost je proto také
`O(p · (1 + log log(s+p+2)))` a výsledek délky `p` vyžaduje alespoň `Ω(p)`
času. Paměť včetně mezivýsledků je `O(p + log log(s+p+2))`.

Optimalizované řešení může být v praxi rychlejší díky menšímu počtu
operací na znak, ale tyto dvě implementace nemají prokázanou rozdílnou
asymptotickou složitost: jejich nejhorší časová složitost je stejná.
Pro splnění požadavku zadání na různé asymptotické složitosti je potřeba
zvolit nebo implementovat jiný optimalizovaný algoritmus. V přesném bitovém
modelu Pythonu je navíc třeba započítat cenu operací s celými čísly podle
počtu bitů v `start`.

## Co doplnit pro odevzdání

- Technickou zprávu nebo prezentaci s popisem problému, zdroji, prostředím,
  odvozením složitostí, grafem a diskuzí výsledků.
- Vedle hlavního měření na náhodných datech také měření na relevantních
  hraničních datech.
- Nahradit nebo doplnit optimalizované řešení tak, aby mělo prokazatelně
  jinou asymptotickou složitost než naivní varianta.
- V technické zprávě uvést externí zdroj problému a ověřit, že odkaz uvedený
  výše odpovídá použitému algoritmickému problému.

## Soubory

- `substring_benchmark.py` – obě řešení, generování seedů, měření a grafy.
- `requirements.txt` – závislost pro vykreslení grafu.
- `benchmark_<délka>.png` – samostatný graf pro každou měřenou délku hesla.
- `find_src.py`, `find_in_seed.py` – původní implementace.
- `IAL-Bonus-ukol.pdf` – zadání bonusového úkolu.
