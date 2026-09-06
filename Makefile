# quotelock — Makefile is the source of truth for how to run anything.
# Citation checker, not an approval. Verbatim or nothing.

PYTHON ?= uv run python
export PYTHONPATH := src:.

.PHONY: help install check-extraction check-extraction-naive corpus refresh fresh \
        check refute html test all

help:
	@echo "quotelock — citation checker, not an approval"
	@echo ""
	@echo "  make check-extraction       run corruption suite (correct must pass)"
	@echo "  make check-extraction-naive naive pipeline must fail every case"
	@echo "  make refresh                ONLY networked step — snapshot into sources/"
	@echo "  make corpus                 build DB from sources/ (offline)"
	@echo "  make check FILE=x.md        stage 1 check"
	@echo "  make refute FILE=x.md       stage 1 + stage 2"
	@echo "  make fresh                  exit 1 if a source fingerprint moved"
	@echo "  make html                   self-contained HTML surface"
	@echo "  make test                   pytest (false-green focused)"
	@echo "  make all                    suite + corpus + test + html"

install:
	uv sync --extra dev

check-extraction:
	$(PYTHON) -m suite correct

check-extraction-naive:
	$(PYTHON) -m suite naive

# Full DoD: naive fails all, correct passes all
check-extraction-dod: check-extraction-naive check-extraction

refresh:
	$(PYTHON) -m quotelock.corpus.refresh

corpus:
	$(PYTHON) -m quotelock.corpus.loader

check:
	@test -n "$(FILE)" || (echo "usage: make check FILE=path" >&2; exit 2)
	$(PYTHON) -m quotelock check $(FILE)

refute:
	@test -n "$(FILE)" || (echo "usage: make refute FILE=path" >&2; exit 2)
	$(PYTHON) -m quotelock check --refute $(FILE)

fresh:
	$(PYTHON) -m quotelock fresh

html:
	$(PYTHON) -m quotelock html --out html/index.html

test:
	$(PYTHON) -m pytest -q

all: check-extraction-dod corpus test html
