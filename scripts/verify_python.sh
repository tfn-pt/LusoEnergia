#!/bin/bash
set -e
PYTHON=".venv/Scripts/python.exe"
if [ ! -f "$PYTHON" ]; then
    PYTHON=".venv/bin/python"
fi
# Caminho absoluto (calculado aqui, nunca escrito à mão): o kernel dos notebooks corre noutra pasta.
export PYTHONPATH="$(pwd)/src${PYTHONPATH:+:$PYTHONPATH}"
# Usar o jupyter-nbconvert do venv e não um global que esteja antes no PATH.
export PATH="$(cd "$(dirname "$PYTHON")" && pwd):$PATH"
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
