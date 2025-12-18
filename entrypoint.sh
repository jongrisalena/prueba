#!/bin/bash
set -e # Si algún comando falla termina el script

cd /app # Cambia directorio a app

echo ">>> Arrancando backend en segundo plano..."
# Iniciar FastAPI primero
uvicorn app.main:app --host 0.0.0.0 --port 8000 &
FASTAPI_PID=$! # Guarda el PID (Process ID) del proceso de FastAPI para poder monitorearlo luego

echo ">>> Esperando que FastAPI esté listo..."
# Esperar a que la API responda 30 intentos (60 segundos máximo)
for i in {1..30}; do
    if curl -s http://localhost:8000/health >/dev/null; then
        echo ">>> FastAPI está listo!"
        break # Sale del bucle si la API responde correctamente
    fi
    echo ">>> Esperando FastAPI... ($i/30)"
    sleep 2 # Espera 2 segundos entre cada intento
done

echo ">>> Ejecutando run_scans.sh en segundo plano..."
# Ejecutar scans en background sin bloquear
# ( ... ): crea un subshell para agrupar los comandos
# bash scripts/run_scans.sh: ejecuta el script de escaneos
# 2>&1: redirige stderr (2) a stdout (1)
# | tee /app/reports/scan_log.txt: 
#   - Muestra la salida en la terminal
#   - Guarda una copia en el archivo de log
# &: ejecuta todo el subshell en segundo plano
(bash scripts/run_scans.sh 2>&1 | tee /app/reports/scan_log.txt) &

echo ">>> Manteniendo contenedor activo..."
# wait: espera a que el proceso con el PID especificado termine
# Esto mantiene el script principal en ejecución hasta que FastAPI se detenga
wait $FASTAPI_PID