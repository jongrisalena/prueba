#!/usr/bin/env bash
set -euo pipefail
mkdir -p reports

# Excluir metadata de paquetes (falso positivo de JWT en ejemplos)
trivy fs --scanners vuln,secret,misconfig \
  --skip-files "**/*.dist-info/METADATA" \
  --format table \
  --output reports/trivy_fs.txt . || true

echo "Trivy FS scan completed. See reports/trivy_fs.txt"