"""
Repositorio de usuarios con SQLModel
Proporciona métodos para operaciones CRUD (crear, leer, actualizar y borrar) con usuarios en la base de datos
"""
from typing import Optional # Importa Optional para valores que pueden ser None
from sqlmodel import Session, select # Importa Session para conexión BD y select para consultas
from app.models.user import User # Importa el modelo User

class SQLModelUserRepository:
    """
    Repositorio para operaciones CRUD con usuarios.
    
    Esta clase maneja todas las interacciones con la tabla de usuarios
    usando SQLModel (une SQLAlchemy + Pydantic).
    
    """
    def __init__(self, session: Session):
        """
        Inicializa el repositorio con una sesión de base de datos.
        
        Args:
            session (Session): Sesión activa de SQLModel para operaciones de BD
        """
        self._session = session # Almacena la sesión de base de datos como atributo privado
    
    def find_by_username(self, username: str) -> Optional[User]:
        """
        Busca un usuario por su nombre de usuario.
        
        Args:
            username (str): Nombre de usuario a buscar
            
        Returns:
            Optional[User]: El usuario encontrado o None si no existe
        """
        # Crea y ejecuta una consulta para buscar usuario por username
        return self._session.exec(select(User).where(User.username == username)).first()
    
    def find_by_email(self, email: str) -> Optional[User]:
        """
        Busca un usuario por su dirección de email.
        
        Args:
            email (str): Email del usuario a buscar
            
        Returns:
            Optional[User]: El usuario encontrado o None si no existe
        """
        # Crea y ejecuta una consulta para buscar usuario por email
        return self._session.exec(select(User).where(User.email == email)).first()
    
    def find_by_username_or_email(self, identifier: str) -> Optional[User]:
        """
        Busca un usuario por username o email.
        
        Útil para login donde el usuario puede usar cualquiera de los dos.
        
        Args:
            identifier (str): Username o email del usuario
            
        Returns:
            Optional[User]: El usuario encontrado o None si no existe
        """
        # Crea una consulta que busca por username o email usando operador OR (|)
        return self._session.exec(
            select(User).where((User.username == identifier) | (User.email == identifier))
        ).first()
    
    def find_by_id(self, user_id: int) -> Optional[User]:
        """
        Busca un usuario por su ID.
        
        Args:
            user_id (int): ID numérico del usuario
            
        Returns:
            Optional[User]: El usuario encontrado o None si no existe
        """
        # Usa el método get() de SQLModel que es más eficiente para buscar por ID
        return self._session.get(User, user_id)
    
    def create(self, user: User) -> User:
        """
        Crea un nuevo usuario en la base de datos.
        
        Args:
            user (User): Objeto usuario con los datos a insertar
            
        Returns:
            User: El usuario creado con su ID generado
        """
        self._session.add(user) # Añade el usuario a la sesión para inserción
        self._session.commit() # Confirma la transacción en la base de datos
        self._session.refresh(user) # Actualiza el objeto con los valores de la BD
        return user # Devuelve el usuario creado
    
    def exists_username(self, username: str) -> bool:
        """
        Verifica si ya existe un usuario con el username dado.
        
        Args:
            username (str): Nombre de usuario a verificar
            
        Returns:
            bool: True si ya existe, False si está disponible
        """
        # Reutiliza find_by_username y verifica si devolvió un usuario o None
        return self.find_by_username(username) is not None
    
    def exists_email(self, email: str) -> bool:
        """
        Verifica si ya existe un usuario con el email dado.
        
        Args:
            email (str): Email a verificar
            
        Returns:
            bool: True si ya existe, False si está disponible
        """
        # Reutiliza find_by_email y verifica si devolvió un usuario o None
        return self.find_by_email(email) is not None