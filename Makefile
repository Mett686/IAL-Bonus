PYTHON ?= python3
PDFLATEX ?= pdflatex
SCRIPT := substring_benchmark.py

.PHONY: all benchmark run install check clean help

all: benchmark

benchmark run:
	$(PYTHON) $(SCRIPT)

zprava.pdf: zprava.tex
	$(PDFLATEX) -interaction=nonstopmode -halt-on-error $<

zip: zprava.pdf README.md substring_benchmark.py
	zip xknotem00 zprava.pdf README.md substring_benchmark.py

install:
	$(PYTHON) -m pip install matplotlib

check:
	$(PYTHON) -m compileall -q $(SCRIPT)
	$(PYTHON) -c "from substring_benchmark import find_substring_naive, find_substring_optimized; seed='abacabadabacaba'; cases=((0, 20), (8, 40), (100, 25), (100000, 500)); assert all(find_substring_naive(seed, start, length) == find_substring_optimized(seed, start, length) for start, length in cases)"

clean:
	$(PYTHON) -c "import pathlib; [path.unlink() for path in pathlib.Path('.').glob('benchmark_*.png')]; __import__('shutil').rmtree('__pycache__', ignore_errors=True)"

help:
	@printf '%s\n' \
		"make benchmark  - run the benchmark and generate graphs" \
		"make run        - alias for make benchmark" \
		"make zprava.pdf - build the PDF report from zprava.tex" \
		"make install    - install Matplotlib" \
		"make check      - compile and verify both implementations" \
		"make clean      - remove generated graphs and Python caches" \
		"make help       - show this help"
