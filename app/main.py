"""
Punto de entrada principal de la aplicación FastAPI
Configura la aplicación, middleware, rutas y manejadores de excepciones
"""
import logging  # Importa módulo de logging para registro de eventos
import os  # Importa módulo del sistema operativo

from fastapi import FastAPI, Request  # Importa componentes principales de FastAPI
from fastapi.responses import JSONResponse  # Importa respuesta JSON
from fastapi.exceptions import RequestValidationError  # Importa excepción de validación
from fastapi.middleware.cors import CORSMiddleware

from slowapi import Limiter, _rate_limit_exceeded_handler  # Importa componentes de rate limiting
from slowapi.errors import RateLimitExceeded  # Importa excepción de límite excedido
from slowapi.util import get_remote_address  # Importa función para obtener IP del cliente

from dotenv import load_dotenv

from app.routers.users import users  # Importa router de usuarios
from app.routers.auth import auth  # Importa router de autenticación
from app.routers.vulnerabilities import vulnerabilities  # Importa router de vulnerabilidades

from app.core.database import create_db_and_tables  # Importa función para crear tablas de BD
from app.middlewares.security_headers_middleware import SecurityHeadersMiddleware  # Middleware de seguridad
from app.handlers.exception_handlers import (
    validation_exception_handler,  # Manejador de excepciones de validación
    general_exception_handler,  # Manejador de excepciones generales
)
from app.core.log_config import setup_logging  # Configuración de logging

import uvicorn  # Servidor ASGI

# Crear directorio de logs si no existe
os.makedirs("logs", exist_ok=True)  # Asegurar que el directorio de logs existe
setup_logging()  # Configurar sistema de logging de la aplicación

app = FastAPI(title="Secure API Starter")  # Crear instancia principal de la aplicación FastAPI

# Configuración CORS - IMPORTANTE para permitir peticiones desde el frontend
cors_origins = os.getenv("CORS_ORIGINS", "https://localhost:8443").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["Content-Type", "Authorization", "Accept", "Origin", "X-Requested-With"],
)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)  # Configurar limiter usando IP del cliente
app.state.limiter = limiter  # Añadir limiter a la app
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # Handler rate limit

# Middleware de seguridad
app.add_middleware(SecurityHeadersMiddleware)

# Manejadores de excepciones personalizados
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)


@app.on_event("startup")
def on_startup():
    """
    Evento que se ejecuta al iniciar la aplicación.

    Realiza tareas de inicialización como:
    - Configurar logging
    - Crear tablas de base de datos (para usuarios, tokens, etc.)
    """
    logging.info("Iniciando la aplicación")
    create_db_and_tables()  # Crear o actualizar tablas en la base de datos
    logging.info("Base de datos preparada")
    # Ya NO se hace seed de vulnerabilidades; ahora se leen/escriben desde JSON.


@app.get("/")
def read_root():
    """
    Endpoint raíz de la API.

    Retorna mensaje de bienvenida y enlace a documentación.
    """
    return {"message": "Bienvenido a nuestra API!", "docs": "/docs"}


@app.get("/health")
def health():
    """
    Endpoint de health check.
    """
    return {"status": "ok"}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler_local(request: Request, exc: RequestValidationError):
    """
    Manejador personalizado para errores de validación.
    Oculta detalles internos por seguridad.
    """
    return JSONResponse(
        status_code=422,  # Código HTTP 422 Unprocessable Entity
        content={"detail": "Datos de entrada inválidos"},
    )


@app.exception_handler(Exception)
async def general_exception_handler_local(request: Request, exc: Exception):
    """
    Manejador personalizado para excepciones generales.
    """
    return JSONResponse(
        status_code=500,  # Código HTTP 500 Internal Server Error
        content={"detail": "Error interno del servidor"},
    )


# Incluir routers (agrupaciones de endpoints)
app.include_router(auth.router, prefix="/auth", tags=["auth"])  # Endpoints de autenticación
app.include_router(users.router, prefix="/users", tags=["users"])  # Endpoints de usuarios
app.include_router(vulnerabilities.router, prefix="/stats", tags=["stats"])  # Endpoints de vulnerabilidades

load_dotenv()  # Carga variables desde .env

if __name__ == "__main__":
    """
    Punto de entrada para ejecución directa del servidor.

    Solo se ejecuta cuando el archivo se corre directamente (no cuando se importa).
    """
    host = os.getenv("HOST", "127.0.0.1")  # Por defecto localhost
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "False").lower() == "true"

    uvicorn.run("app.main:app", host=host, port=port, reload=debug)
