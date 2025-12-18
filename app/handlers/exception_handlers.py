"""
Manejadores de excepciones globales para la API
Captura los errores y devuelve respuestas JSON
"""
from fastapi import Request, status # Request para info de la petición
from fastapi.responses import JSONResponse # Para devolver respuestas JSON
from fastapi.exceptions import RequestValidationError # Error específico de validación
import logging # Para guardar los errores en logs

# Crea una "libreta de notas" para este archivo específico
# Así cuando escribamos mensajes, sabremos que vienen de aquí
logger = logging.getLogger(__name__)


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Manejador para errores de validación de entrada.
    
    Args:
        request: Información de la petición HTTP
        exc: El error de validación que ocurrió
    
    Returns:
        Respuesta JSON con código 422 (Unprocessable Entity)
    """
    # Obtiene la ruta de la API llamada
    # Path seguro (estructura del endpoint sin datos sensibles)
    safe_path = request.scope.get("route").path if request.scope.get("route") else "unknown"

    # Guarda log interno sin mostrar contenido sensible ni stack trace
    logger.warning(f"Validation error on {safe_path}")
    
    # Devuelve respuesta al usuario
    return JSONResponse(
        status_code=422, # Código HTTP: Datos inválidos
        content={"detail": "Datos de entrada inválidos"}  # Mensaje para el usuario
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Manejador para cualquier error que no se haya capturado antes.
    
    Args:
        request: Información de la petición HTTP
        exc: Cualquier excepción no manejada
    
    Returns:
        Respuesta JSON con código 500 (Internal Server Error)
    """
    # Obtiene la ruta de la API llamada
    # Path seguro del endpoint
    safe_path = request.scope.get("route").path if request.scope.get("route") else "unknown"

    # Guarda log interno sin exponer información sensible (y sin stack trace)
    logger.error(f"Internal error on {safe_path}")
    
    # Devuelve respuesta al usuario
    return JSONResponse(
        status_code=500, # Código HTTP: Error interno del servidor
        content={"detail": "Error interno del servidor"} # Mensaje genérico para el usuario
    )