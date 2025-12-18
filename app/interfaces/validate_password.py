"""
Interfaz para validar contraseñas
Define cómo debe comportarse cualquier clase que verifique contraseñas
"""
from typing import Protocol # Importa Protocol para crear interfaces

class PasswordValidator(Protocol):
    """
    Contrato para validar contraseñas.
    
    Esto define la operación que debe tener cualquier clase que 
    verifique si una contraseña cumple con los requisitos de seguridad.
    """
    def check_password(self, password: str) -> bool:
        """
        Verifica si una contraseña cumple los requisitos de seguridad.
        
        Args:
            password: La contraseña a validar
            
        Returns:
            True si la contraseña es válida, False si no
        """
        ... # Significan que esto debe implementarse en clases reales