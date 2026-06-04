.PHONY: test lint run seed

test:
	pytest tests/ -v

lint:
	ruff check engine/ tests/

run:
	uvicorn engine.main:app --reload

seed:
	python -m engine.db.seed
