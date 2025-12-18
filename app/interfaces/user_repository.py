"""
Interfaz para repositorio de usuarios
Define cómo debe comportarse cualquier clase que gestione usuarios en la base de datos
"""
from typing import Protocol, Optional # Importa Protocol para crear interfaces y Optional para tipos que pueden ser None
from app.models.user import User # Importa el modelo de usuario

class UserRepository(Protocol):
    """
    Contrato para manejar usuarios en la base de datos.
    
    Esto define todas las operaciones que debe tener cualquier clase que gestione usuarios.
    """
    def find_by_username(self, username: str) -> Optional[User]:
        """
        Busca usuario por username
        Args:
            username: El nombre de usuario a buscar
            
        Returns:
            El usuario si se encuentra, None si no existe
        """
        ... # Significan que esto debe implementarse en clases reales
    
    def find_by_email(self, email: str) -> Optional[User]:
        """
        Busca usuario por email
        Args:
            email: El email a buscar
            
        Returns:
            El usuario si se encuentra, None si no existe
        """
        ...
    
    def find_by_username_or_email(self, identifier: str) -> Optional[User]:
        """
        Busca usuario por username o email
        Útil para login, donde el usuario puede entrar con uno u otro.
        
        Args:
            identifier: Puede ser username o email
            
        Returns:
            El usuario si se encuentra, None si no existe
        """
        ...
    
    def find_by_id(self, user_id: int) -> Optional[User]:
        """
        Busca usuario por ID
        Args:
            user_id: El ID numérico del usuario
            
        Returns:
            El usuario si se encuentra, None si no existe
        """
        ...
    
    def create(self, user: User) -> User:
        """
        Crea un nuevo usuario en la base de datos
        Args:
            user: El objeto usuario con sus datos
            
        Returns:
            El usuario creado
        """
        ...
    
    def exists_username(self, username: str) -> bool:
        """
        Verifica si existe un usuario con ese username
        Útil para validar antes de crear un nuevo usuario.
        
        Args:
            username: Nombre de usuario a verificar
            
        Returns:
            True si ya existe, False si está disponible
        """
        ...
    
    def exists_email(self, email: str) -> bool:
        """
        Verifica si existe un usuario con ese email
        Args:
            email: Email a verificar
            
        Returns:
            True si ya existe, False si está disponible
        """
        ...