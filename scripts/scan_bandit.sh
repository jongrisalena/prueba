#!/usr/bin/env bash
set -euo pipefail

mkdir -p reports

echo "Ejecutando Bandit..."

# Ejecutar bandit y capturar el exit code
# Exit code 1 = issues encontrados (esto es normal)
# Exit code 0 = sin issues
# Exit code > 1 = error real
set +e  # Desactivar exit on error temporalmente
bandit -r app -f html -o reports/bandit_report.html
BANDIT_EXIT=$?
set -e  # Reactivar exit on error

if [ $BANDIT_EXIT -eq 0 ]; then
    echo " Bandit: Sin vulnerabilidades encontradas"
elif [ $BANDIT_EXIT -eq 1 ]; then
    echo "  Bandit: Vulnerabilidades encontradas (ver reports/bandit_report.html)"
else
    echo " Bandit: Error durante el escaneo (exit code: $BANDIT_EXIT)"
    exit $BANDIT_EXIT
fi

# Verificar que el archivo se creó
if [ -f reports/bandit_report.html ]; then
    echo " Reporte generado: reports/bandit_report.html"
else
    echo " ERROR: No se generó el archivo reports/bandit_report.html"
    exit 1
fi
