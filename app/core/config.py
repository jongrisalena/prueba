'''
Gestión de configuración de la aplicación
'''
from pydantic_settings import BaseSettings # Importa BaseSettings para manejar configuraciones con validación
from functools import lru_cache # Importa lru_cache para implementar el patrón singleton con caché

class Settings(BaseSettings):
    """
    Clase de configuración principal de la aplicación.
    
    Define las variables de configuración con sus valores por defecto
    y valida automáticamente usando Pydantic.
    """
    # Base de datos
    database_url: str = "sqlite:///./database/data.db" # Valor por defecto: SQLite local en la carpeta database (luego cambiamos a postgresql)
    
    # JWT
    secret_key: str # Clave secreta, se proporciona en .env
    algorithm: str = "HS256" # Algoritmo por defecto para JWT
    access_token_exp_min: int = 30 # Tokens expiran en 30 minutos por defecto
    
    # Rate limiting
    rate_limit_register: str = "3/minute" # 3 registros por minuto
    rate_limit_login: str = "5/minute" # 5 logins por minuto
    rate_limit_logout: str = "10/minute" # 10 logouts por minuto
    rate_limit_general: str = "30/minute" # 100 peticiones generales por minuto
    rate_limit_sensitive: str = "5/minute" # 5 peticiones sensibles por minuto
    
    # Validaciones
    password_min_length: int = 8 # Contraseñas mínimo 8 caracteres
    username_min_length: int = 3 # Usernames mínimo 3 caracteres
    username_max_length: int = 50 # Usernames máximo 50 caracteres
    
    # Admin inicial
    admin_username: str = "admin"
    admin_email: str = "admin@example.com"
    admin_password: str
    
    class Config:
        """
        Clase de configuración de Pydantic para la clase Settings.
        
        - Busca los datos en el archivo .env
        - No distingue entre mayúsculas y minúsculas
        """
        env_file = ".env" # Archivo desde donde cargar variables de entorno
        case_sensitive = False # No distingue mayúsculas/minúsculas en nombres de variables

@lru_cache()
def get_settings() -> Settings:
    """
    Obtiene la configuración de la aplicación
    
    La primera vez lee el archivo .env,
    las siguientes veces usa lo que ya leyó.
    Esto hace que sea más rápido.
    """
    return Settings()
