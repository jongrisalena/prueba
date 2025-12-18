"""
Interfaz para hashear contraseñas
Define cómo debe comportarse cualquier clase que hashee contraseñas
"""
from typing import Protocol # Importa Protocol para crear interfaces

class PasswordHasher(Protocol):
    """
    Contrato que debe seguir cualquier clase que hashee contraseñas.
    
    No hace nada por sí solo, solo define las reglas.
    """
    def hash(self, password: str) -> str:
        """
        Convierte una contraseña en texto plano a un hash.
        
        Args:
            password: La contraseña en texto plano
            
        Returns:
            El hash (código encriptado) de la contraseña
        """
        ... # Significan que esto debe implementarse en clases reales
    
    def verify(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verificar si una contraseña coincide con un hash.
        
        Args:
            plain_password: Contraseña en texto plano para verificar
            hashed_password: Hash guardado para comparar
            
        Returns:
            True si la contraseña es correcta, False si no
        """
        ...