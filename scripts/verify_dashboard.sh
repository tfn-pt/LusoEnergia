#!/bin/bash
set -e
if [ ! -f dashboard/package-lock.json ]; then
    echo "verify_dashboard: ainda não implementado"
    exit 1
fi
cd dashboard
npm ci
npm run build
npm run test:contract
echo "verify_dashboard: build e contrato concluídos"
