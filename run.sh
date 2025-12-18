#!/bin/bash

# Script para iniciar el proyecto Linux

set -e
# --- CREAR O VERIFICAR EL ENTORNO VIRTUAL ---
if [ ! -d "venv" ]; then
    python3 -m venv venv    # Crea un entorno virtual llamado
else
    echo "El entorno virtual ya existe"
fi
# --- ACTIVAR EL ENTORNO VIRTUAL ---

source venv/bin/activate    # Activa el entorno virtual para usar sus dependencias

# --- ACTUALIZAR E INSTALAR DEPENDENCIAS ---

python -m pip install --upgrade pip    # Actualiza pip a la última versión
python -m pip install -r requirements.txt    # Instala todas las dependencias del proyecto

# --- CREAR DIRECTORIO PARA LA BASE DE DATOS ---
if [ ! -d "database" ]; then
    mkdir database    # Crea el directorio 'database' si no existe
else
    echo "La base de datos ya existe"
fi

# --- INICIAR EL SERVIDOR FASTAPI CON UVICORN ---
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
# Ejecuta la aplicación FastAPI definida en app/main.py
# --host 0.0.0.0 → accesible desde cualquier dirección IP
# --port 8000 → el puerto donde se sirve la aplicación
# --reload → reinicia automáticamente al detectar cambios en el código (modo desarrollo)