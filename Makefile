.PHONY: setup data test lint-paths verify_python artifacts dashboard verify_dashboard determinism presentation package

PYTHON ?= $(if $(wildcard .venv/Scripts/python.exe),.venv/Scripts/python.exe,.venv/bin/python)

setup:
	python -m venv .venv
	$(PYTHON) -m pip install -r requirements.txt
	$(PYTHON) -m pip install -e .

data:
	$(PYTHON) -c "from lusoenergia.config import carregar_config; from lusoenergia.io import ensure_raw; print(ensure_raw(carregar_config()))"

test:
	$(PYTHON) -m pytest -q

lint-paths:
	bash scripts/lint_paths.sh

verify_python:
	bash scripts/verify_python.sh

artifacts:
	@if test -f src/lusoenergia/artifacts.py; then PYTHONPATH=src $(PYTHON) -m lusoenergia.artifacts; else echo 'artifacts: ainda não implementado'; exit 1; fi

dashboard:
	@if test -f dashboard/package.json; then cd dashboard && npm ci && npm run dev; else echo 'dashboard: ainda não implementado'; exit 1; fi

verify_dashboard:
	bash scripts/verify_dashboard.sh

determinism:
	PYTHONPATH=src $(PYTHON) -m lusoenergia.determinism

presentation:
	PYTHONPATH=src $(PYTHON) -m lusoenergia.apresentacao

package:
	PYTHONPATH=src $(PYTHON) -m lusoenergia.package
