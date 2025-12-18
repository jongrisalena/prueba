"""
Servicio de gestión de contraseñas
Proporciona métodos para hashing y verificación segura de contraseñas
"""
from app.interfaces.hash_password import PasswordHasher # Importa la interfaz del hasher

class PasswordService:
    """
    Servicio para manejo seguro de contraseñas.
    
    Hace de intermediario para el hash, así puedes cambiar el algoritmo fácilmente
    """
    def __init__(self, hasher: PasswordHasher):
        """
        Inicializa el servicio con un hasher específico.
        
        Args:
            hasher (PasswordHasher): Implementación concreta del hasher
        """
        self._hasher = hasher # Almacena la instancia del hasher
    
    def hash_password(self, password: str) -> str:
        """
        Convierte una contraseña en texto plano a un hash seguro.
        
        Args:
            password (str): Contraseña en texto plano a hashear
            
        Returns:
            str: Hash seguro de la contraseña (no reversible)
        """
        return self._hasher.hash(password) # Delega el hashing al objeto hasher
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verifica si una contraseña en texto plano coincide con un hash almacenado.
        
        Args:
            plain_password (str): Contraseña en texto plano a verificar
            hashed_password (str): Hash almacenado en la base de datos
            
        Returns:
            bool: True si la contraseña es correcta, False si no coincide
        """
        return self._hasher.verify(plain_password, hashed_password) # Delega la verificación al objeto hasher