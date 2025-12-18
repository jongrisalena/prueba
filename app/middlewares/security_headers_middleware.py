"""
Middleware para añadir cabeceras de seguridad HTTP
Protege la aplicación contra ataques comunes añadiendo encabezados de seguridad
"""
# Importa las herramientas necesarias de Starlette/FastAPI
from starlette.middleware.base import BaseHTTPMiddleware # Clase base para middlewares
from starlette.requests import Request # Para manejar peticiones HTTP
from starlette.responses import Response # Para manejar respuestas HTTP

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware que añade encabezados de seguridad a todas las respuestas HTTP.
    
    Filtro de seguridad por el que pasan todas las peticionesantes de llegar 
    a tu aplicación y todas las respuestas antes de salir al navegador.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        """
        Procesa la petición y añade cabeceras de seguridad a la respuesta.
        
        Args:
            request: La petición HTTP entrante
            call_next: Función para continuar con el siguiente paso del pipeline
            
        Returns:
            La respuesta HTTP con las cabeceras de seguridad añadidas
        """
        # Obtiene la respuesta normal de la aplicación
        response = await call_next(request)
        
        # No aplicar CSP restrictivo en rutas de documentación
        # Swagger UI (/docs) necesita cargar CSS y JS externos para funcionar
        if not request.url.path.startswith("/docs") and not request.url.path.startswith("/openapi.json") and not request.url.path.startswith("/redoc"):
            # Solo permite recursos de nuestro propio servidor, bloqueando el resto
            response.headers["Content-Security-Policy"] = "default-src 'self'"
        
        # Cabeceras de seguridad HTTP
        # Evita que el navegador adivine el tipo de contenido y ejecute archivos peligrosos
        response.headers["X-Content-Type-Options"] = "nosniff" 
        # Impide que la página se muestre dentro de un iframe de otro dominio
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        # Bloquea la página si el navegador detecta un ataque XSS básico
        response.headers["X-XSS-Protection"] = "1; mode=block"
        # Limita la información enviada en el encabezado Referer al navegar entre dominios
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        # Deshabilita el uso de geolocalización, micrófono y cámara en la web
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        
        return response # Devuelve la respuesta con todas las protecciones