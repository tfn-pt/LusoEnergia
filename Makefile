.PHONY: setup data test lint-paths verify_python artifacts dashboard verify_dashboard determinism package

PYTHON ?= .venv/Scripts/python.exe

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
	@if test -f src/lusoenergia/artifacts.py; then $(PYTHON) -m lusoenergia.artifacts; else echo 'artifacts: ainda não implementado'; exit 1; fi

dashboard:
	@if test -f dashboard/package.json; then cd dashboard && npm install && npm run dev -- --host 127.0.0.1; else echo 'dashboard: ainda não implementado'; exit 1; fi

verify_dashboard:
	bash scripts/verify_dashboard.sh

determinism:
	@if test -f src/lusoenergia/ausencias.py; then echo 'determinism: ainda não implementado'; exit 1; else echo 'determinism: ainda não implementado'; exit 1; fi

package:
	@if test -f scripts/package.py; then $(PYTHON) scripts/package.py; else echo 'package: ainda não implementado'; exit 1; fi
