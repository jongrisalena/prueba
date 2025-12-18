"""
Endpoints de autenticación
Maneja el registro, login y logout
"""
from typing import Optional # Importa Optional para tipos que pueden ser None
from fastapi import APIRouter, Depends, Security, status, Request, HTTPException, Header # Importa componentes de FastAPI
from fastapi.security import OAuth2PasswordRequestForm # Importa formulario estándar para login OAuth2
from sqlmodel import Session # Importa Session para conexión con base de datos
from slowapi import Limiter # Importa Limiter para limitar peticiones
from slowapi.util import get_remote_address  # Importa función para obtener IP del cliente
import logging # Importa logging para registrar eventos

from app.repositories.revoked_token_repository import RevokedTokenRepository # Importa repositorio para tokens revocados
from app.models.user import User # Importa modelo de usuario
from app.models.schemas import UserCreate, AuthResponse  # Importa esquemas Pydantic
from app.core.security import get_current_user, get_token_expiration, oauth2_scheme # Importa utilidades de seguridad
from app.core.database import get_session # Importa función para obtener sesión de BD
from app.core.config import get_settings # Importa función para obtener configuración
from app.services.auth_ser import AuthService # Importa servicio de autenticación
from app.services.password_ser import PasswordService # Importa servicio de contraseñas
from app.repositories.sqlmodel_user_repository import SQLModelUserRepository # Importa repositorio de usuarios
from app.validators.validate_secure_password import ValidateSecurePassword # Importa validador de contraseñas seguras
from app.validators.validate_username import ValidateUsername # Importa validador de nombres de usuario
from app.hash.hash_password_argon2 import Argon2PasswordHasher # Importa hasher de contraseñas


settings = get_settings() # Obtiene la configuración de la aplicación
limiter = Limiter(key_func=get_remote_address) # Inicializa el limitador de peticiones usando la dirección IP del cliente
router = APIRouter() # Crea un router de FastAPI para los endpoints de autenticación


def get_auth_service(session: Session = Depends(get_session)) -> AuthService:
    """
    Factory: Inyección de dependencias para AuthService.
    
    Crea y configura todas las dependencias necesarias para el servicio
    de autenticación.
    
    Args:
        session (Session): Sesión de base de datos inyectada por FastAPI
        
    Returns:
        AuthService: Instancia configurada del servicio de autenticación
    """
    user_repo = SQLModelUserRepository(session) # Crea repositorio de usuarios con la sesión de BD
    hasher = Argon2PasswordHasher() # Crea instancia del hasher Argon2
    password_service = PasswordService(hasher)  # Crea servicio de contraseñas con el hasher
    password_validator = ValidateSecurePassword() # Crea validador de contraseñas seguras
    username_validator = ValidateUsername()  # Crea validador de nombres de usuario
    
    # Devuelve instancia de AuthService con todas las dependencias
    return AuthService(
        user_repository=user_repo,
        password_service=password_service,
        password_validator=password_validator,
        username_validator=username_validator
    )

# Decorador que define un endpoint POST en /register y devuelve un modelo AuthResponse con código 201
@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
# Decorados que limita cuántas veces se puede llamar al register
@limiter.limit(settings.rate_limit_register)
def register(
    request: Request,
    user_data: UserCreate,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Registra un nuevo usuario en el sistema.
    
    Endpoint público que permite crear una nueva cuenta de usuario.
    
    Args:
        request (Request): Objeto request de FastAPI
        user_data (UserCreate): Datos del usuario a registrar
        auth_service (AuthService): Servicio de autenticación inyectado
        
    Returns:
        AuthResponse: Respuesta con datos del usuario y token de acceso
    """
    # El servicio de autenticación maneja el registro
    return auth_service.register_user(user_data)

# Decorador que define un endpoint POST en /login y devuelve un modelo AuthResponse
@router.post("/login", response_model=AuthResponse)
# Decorados que limita cuántas veces se puede llamar al login
@limiter.limit(settings.rate_limit_login)
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Autentica un usuario existente.
    
    Endpoint público que permite a usuarios existentes iniciar sesión.
    
    Args:
        request (Request): Objeto request de FastAPI
        form_data (OAuth2PasswordRequestForm): Datos del formulario de login
        auth_service (AuthService): Servicio de autenticación inyectado
        
    Returns:
        AuthResponse: Respuesta con datos del usuario y token de acceso
    """
    # El servicio de autenticación maneja el inicio de sesión
    return auth_service.authenticate_user(form_data.username, form_data.password)

# Decorador que define el endpoint GET /logout
@router.get("/logout")
# Decorados que limita cuántas veces se puede llamar al logout
@limiter.limit(settings.rate_limit_logout)
def logout(
    request: Request,
    current_user: User = Security(get_current_user),
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session)
):
    """
    Cierra sesión del usuario y revoca su token.
    
    Endpoint protegido que requiere autenticación.
    
    Args:
        request (Request): Objeto request de FastAPI
        current_user (User): Usuario autenticado obtenido del token
        token (str): Token JWT actual del usuario
        session (Session): Sesión de base de datos inyectada
        
    Returns:
        dict: Mensaje de confirmación de logout
    """
    # Obtener fecha de expiración del token
    expires_at = get_token_expiration(token)
    
    # Añadir token a la blacklist para revocarlo
    token_repo = RevokedTokenRepository(session)
    token_repo.add_token(token, expires_at)
    logging.info(f"Logout exitoso: {current_user.username}") # Registrar el logout exitoso
    
    # Devuelve respuesta de éxito
    return {
        "message": "Sesión cerrada correctamente. Token revocado",
        "user": current_user.username
    }