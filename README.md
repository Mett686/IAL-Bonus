# Hledání podřetězce v implicitně generovaném řetězci

Projekt porovnává dva způsoby získání podřetězce z řetězce tvořeného počátečním
seedem a navazujícími bloky. Každý další blok je obrácený výřez již vytvořeného
řetězce; délky bloků rostou po jedné. Seed musí mít alespoň dva znaky.

## Spuštění

Je potřeba Python 3.10 nebo novější. Používají se pouze moduly standardní
knihovny.

```sh
python3 substring_benchmark.py
```

Skript změří výchozích 10 délek podřetězce, každou třikrát, a vypíše průměrný
čas obou řešení v sekundách. Počet opakování, délky, seed i rozsah počáteční
pozice lze změnit předáním parametrů funkci `benchmark`:

```python
from substring_benchmark import benchmark

for n, naive_seconds, optimized_seconds in benchmark(
    sizes=(100, 1_000, 10_000),
    repetitions=5,
    random_seed=42,
):
    print(n, naive_seconds, optimized_seconds)
```

`random_seed` umožňuje zopakovat stejnou sadu náhodných vstupů. `benchmark`
vrací seznam trojic `(n, průměrný_čas_naivní, průměrný_čas_optimalizovaný)`.
Pro vlastní použití jsou dostupné funkce `generate_random_seed`,
`find_substring_naive` a `find_substring_optimized`.

## Řešení a měření

Obě vyhledávací funkce používají stejný seed a 0-based počáteční pozici
(`start=0` označuje první znak). Naivní řešení převádí pozici každého
požadovaného znaku zpět do seedu. Optimalizované řešení využívá hranice
trojúhelníkových bloků a zpracovává souvislé úseky po částech.

Pro každou velikost benchmark vygeneruje seed a počáteční pozici před měřením.
Obě řešení dostanou totožné hodnoty. Jejich výsledky se nejprve porovnají;
kontrola správnosti ani generování vstupu se do naměřeného času nezapočítávají.
Čas zahrnuje vlastní vyhledávání a vytvoření výsledného řetězce. Optimalizované
řešení nevyžaduje samostatné předzpracování.

Naivní řešení kontroluje každý výstupní znak. Jeho čas závisí na počtu
trojúhelníkových bloků, přes které se musí pozice převést. Optimalizované
řešení převádí a kopíruje celé úseky; jeho skutečný čas závisí na počtu
překročených bloků a rekurzivním zpracování jejich částí. Obě řešení musí
vytvořit výsledek délky `n`, takže mají dolní mez času i paměti Ω(n).
Naměřené hodnoty slouží k porovnání jejich praktického chování; přesné
asymptotické odvození pro zvolený rozsah vstupů uveďte v technické zprávě.

## Co doplnit pro odevzdání

- Technickou zprávu nebo prezentaci s popisem problému, zdroji, prostředím,
  odvozením složitostí, grafem a diskuzí výsledků.
- Vedle hlavního měření na náhodných datech také měření na relevantních
  hraničních datech.
- Ověřit, že vybraný problém splňuje požadavek zadání na dvě řešení s různou
  asymptotickou časovou složitostí. Tato implementace zatím dokládá hlavně
  praktické porovnání; samotný benchmark odlišnou asymptotickou složitost
  neprokazuje.
- Uvést externí zdroj problému. Ve vstupních souborech projektu zatím není
  internetový zdroj zadání uveden.

## Soubory

- `substring_benchmark.py` – obě řešení, generování seedů a měření.
- `find_src.py`, `find_in_seed.py` – původní implementace.
- `IAL-Bonus-ukol.pdf` – zadání bonusového úkolu.
