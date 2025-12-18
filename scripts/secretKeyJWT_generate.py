#!/usr/bin/env python3
"""
Genera Secret Key JWT Segura
Script para generar claves secretas aleatorias y seguras para JWT
"""

import secrets # Importa módulo de seguridad para generar datos aleatorios criptográficamente seguros

# Genera una clave secreta de 32 bytes (256 bits) codificada en URL-safe base64
secret_key = secrets.token_urlsafe(32)

print (f"Secret Key JWT= {secret_key}") # Imprime la clave secreta generada
