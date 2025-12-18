"""
Servicio de autenticación
Maneja la lógica de negocio para registro, login y autenticación de usuarios
"""
from fastapi import HTTPException, status # Importa HTTPException para errores y status para códigos HTTP
from app.models import user # Importa el módulo de modelos de usuario
from app.models.user import User # Importa la clase User del modelo
from app.models.schemas import UserCreate, AuthResponse # Importa esquemas Pydantic para entrada/salida
from app.interfaces.user_repository import UserRepository # Importa interfaz del repositorio de usuarios
from app.services.password_ser import PasswordService # Importa servicio de manejo de contraseñas
from app.interfaces.validate_password import PasswordValidator # Importa interfaz de validador de contraseñas
from app.interfaces.validate_username import UsernameValidator # Importa interfaz de validador de usernames
from app.core.security import create_access_token # Importa función para crear tokens JWT
import logging # Importa logging para registrar eventos

TOKEN_TYPE = "bearer" # nosec - no es una contraseña, es el tipo de token

class AuthService:  
    """
    Servicio principal de autenticación.
    
    Une toda la lógica de negocio relacionada con registro,
    autenticación y gestión de sesiones de usuarios.
    
    """  
    def __init__(
        self,
        user_repository: UserRepository,
        password_service: PasswordService,
        password_validator: PasswordValidator,
        username_validator: UsernameValidator
    ):
        """
        Inicializa el servicio de autenticación con sus dependencias.
        
        Args:
            user_repository: Repositorio para acceso a datos de usuarios
            password_service: Servicio para manejo de contraseñas
            password_validator: Validador de seguridad de contraseñas
            username_validator: Validador de formato de nombres de usuario
        """
        self._user_repo = user_repository # Almacena el repositorio de usuarios
        self._password_service = password_service # Almacena el servicio de contraseñas
        self._password_validator = password_validator # Almacena el validador de contraseñas
        self._username_validator = username_validator # Almacena el validador de nombres de usuario
    
    def register_user(self, user_data: UserCreate) -> AuthResponse:
        """
        Registra un nuevo usuario en el sistema.
        
        Valida los datos, crea el usuario y genera un token de acceso.
        
        Args:
            user_data (UserCreate): Datos del usuario a registrar
            
        Returns:
            AuthResponse: Respuesta con datos del usuario y token
            
        Raises:
            HTTPException: Si hay errores de validación o duplicación
        """
        # Verificar unicidad del username y email
        if self._user_repo.exists_username(user_data.username) or self._user_repo.exists_email(user_data.email):
            logging.warning(f"Fallo en el registro") # Registra advertencia
            raise HTTPException(400, detail="Fallo en el registro") # Lanza excepción HTTP 400
        
        # Validar username
        if not self._username_validator.check_username(user_data.username):
            logging.warning(f"Fallo en el registro, usuario inválido") # Registra advertencia
            # Si el formato del username es invalido, devuelve error 400 con un mensaje informativo
            raise HTTPException(status_code=400, detail="Formato del usuario invalido")
        
        # Validar contraseña
        if not self._password_validator.check_password(
            user_data.password,
            username=user_data.username,
            email=user_data.email):
            logging.warning(f"Fallo en el registro, contraseña insegura") # Registra advertencia
            raise HTTPException(status_code=400, detail="La contraseña no cumple los requisitos mínimos de seguridad") # Lanza excepción HTTP 400

        # Crear usuario con contraseña hasheada
        hashed_password = self._password_service.hash_password(user_data.password)
        new_user = User(
            username=user_data.username, # Asigna username
            email=user_data.email, # Asigna email
            hashed_password=hashed_password, # Asigna contraseña hasheada
            role="user" # Asigna rol por defecto
        )

        created_user = self._user_repo.create(new_user) # Guarda el usuario en la base de datos
        logging.info(f"Usuario registrado: {created_user.username}") # Registra éxito
        
        token = self._create_token_for_user(created_user) # Generar token JWT para el usuario
        
        # Devuelve respuesta con los datos necesarios
        return AuthResponse(
            id=created_user.id, # ID del usuario
            username=created_user.username, # Nombre de usuario
            email=created_user.email, # Email del usuario
            access_token=token, # Token JWT generado
            token_type=TOKEN_TYPE # Tipo de token
        )
    
    def authenticate_user(self, username: str, password: str) -> AuthResponse:
        """
        Autentica un usuario existente.
        
        Verifica credenciales y genera un token de acceso si son válidas.
        
        Args:
            username (str): Username o email del usuario
            password (str): Contraseña en texto plano
            
        Returns:
            AuthResponse: Respuesta con datos del usuario y token
            
        Raises:
            HTTPException: Si las credenciales son incorrectas
        """
        user = self._user_repo.find_by_username_or_email(username) # Busca usuario por username o email
        
        # Verifica que el usuario exista y que la contraseña sea correcta
        if not user or not self._password_service.verify_password(password, user.hashed_password):
            logging.warning(f"Login fallido") # Registra advertencia
            raise HTTPException(401,detail="Usuario o contraseña incorrectos") # Devuelve error 401, con mensaje genérico
        
        logging.info(f"Login exitoso: {user.username}") # Registra éxito
        token = self._create_token_for_user(user) # Genera token JWT
        
        # Devuelve respuesta con los datos necesarios
        return AuthResponse(
            id=user.id, # ID del usuario
            username=user.username, # Nombre de usuario
            email=user.email, # Email del usuario
            access_token=token, # Token JWT generado
            token_type=TOKEN_TYPE # Tipo de token
        )
    
    def _create_token_for_user(self, user: User) -> str:
        """
        Crea un token JWT para un usuario.
        
        Método privado que encapsula la creación de tokens.
        
        Args:
            user (User): Objeto usuario para el cual crear el token
            
        Returns:
            str: Token JWT firmado
        """
        token_data = {"sub": str(user.id), "role": user.role} # Datos a incluir en el payload del token
        return create_access_token(token_data) # Crea y devuelve el token JWT