"""
Interfaz para validar usernames
Define cómo debe comportarse cualquier clase que verifique que un username es válido
"""
from typing import Protocol # Importa Protocol para crear interfaces

class UsernameValidator(Protocol):
    """
    Contrato para validar nombres de usuario.
    
    Esta interfaz define la operación que debe tener cualquier clase
    que verifique si un username cumple con las reglas establecidas.
    """
    def check_username(self, username: str) -> bool:
        """
        Verifica si un nombre de usuario cumple las reglas.
        
        Args:
            username: El nombre de usuario a validar
            
        Returns:
            True si el username es válido, False si no
        """
        ... # Significan que esto debe implementarse en clases reales