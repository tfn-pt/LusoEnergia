#!/bin/bash
set -e
echo "A verificar caminhos absolutos proibidos (/content, /home, C:\\)..."
if grep -rnE --exclude='*.pyc' --exclude-dir='__pycache__' "(/content|drive\.mount|/home/|C:\\\\)" src/ notebooks/ tests/ 2>/dev/null; then
    echo "FALHA: Encontrados caminhos absolutos ou referências ao Google Drive!"
    exit 1
fi
echo "Verificação de caminhos limpa."
