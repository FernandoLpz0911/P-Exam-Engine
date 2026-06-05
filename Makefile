VENV    := .venv
PYTHON  := $(VENV)/bin/python
PIP     := $(VENV)/bin/pip
PYTEST  := $(VENV)/bin/pytest
RUFF    := $(VENV)/bin/ruff
UVICORN := $(VENV)/bin/uvicorn

.PHONY: install test lint run dev seed reset-db

install:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install torch --index-url https://download.pytorch.org/whl/cu121
	$(PIP) install -r requirements.txt

test:
	$(PYTEST) tests/ -v

lint:
	$(RUFF) check engine/ tests/

run:
	$(UVICORN) engine.main:app --reload

dev:
	$(UVICORN) engine.main:app --reload & cd frontend && npm run dev

seed:
	$(PYTHON) scripts/write_theory.py
	$(PYTHON) -m engine.db.seed

reset-db:
	rm -f data/app.db
	$(MAKE) seed
