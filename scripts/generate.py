#!/usr/bin/env python3
"""Genera hash - Versión ultra simple"""

import sys
import os

# Añadir ruta
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from app.hash.hash_password_argon2 import Argon2PasswordHasher
except ImportError:
    print("Error: No se encuentra hash_password_argon2")
    sys.exit(1)

# Pedir contraseña (se verá al escribir)
password = input("Contraseña: ").strip()

if not password:
    print("Error: Contraseña vacía")
    sys.exit(1)

# Generar y mostrar hash
hasher = Argon2PasswordHasher()
print(f"\nHash: {hasher.hash(password)}")