.PHONY: setup test lint-paths run-api

setup:
	python3 -m venv .venv
	. .venv/bin/activate && pip install --upgrade pip && pip install -e .

test:
	pytest -q

lint-paths:
	bash scripts/lint_paths.sh

run-api:
	uvicorn lusoenergia.api:app --reload --port 8000
