#!/bin/bash
# Ejecutar scans en background después de 30 segundos
echo ">>> Iniciando scans en 30 segundos..."
sleep 30

echo ">>> Ejecutando scans originales..."
if [ -f /app/scripts/run_scans_original.sh ]; then
    bash /app/scripts/run_scans_original.sh
else
    echo ">>> No se encontró run_scans_original.sh"
fi