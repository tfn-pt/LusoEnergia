#!/bin/bash
set -e
PYTHON=".venv/Scripts/python.exe"
if [ ! -f "$PYTHON" ]; then
    PYTHON=".venv/bin/python"
fi
bash scripts/lint_paths.sh
"$PYTHON" -m pytest -q
mkdir -p build
shopt -s nullglob
notebooks=(notebooks/0*.ipynb)
if [ ${#notebooks[@]} -eq 0 ]; then
    echo "verify_python: notebooks ainda não implementados"
    exit 1
fi
for notebook in "${notebooks[@]}"; do
    "$PYTHON" -m jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=900 --output-dir build/ "$notebook"
done
echo "verify_python: verificação concluída"
