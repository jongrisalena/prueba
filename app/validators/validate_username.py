"""
Valida que el username cumpla con el formato
Implimenta varios controles para que los username sean seguros
"""
import re # Importa módulo para expresiones regulares
from app.core.config import get_settings # Importa función para obtener configuración


class ValidateUsername:
    """
    Validador de nombres de usuario.
    
    Verifica que los nombres de usuario cumplan con las políticas
    establecidas para el sistema.
    """
    def __init__(self):
        """
        Inicializa el validador con configuración de la aplicación.
        """
        self.settings = get_settings() # Obtiene configuración
    
    def check_username(self, username: str) -> bool:
        """
        Valida formato de username según políticas establecidas.
        
        Realiza dos verificaciones principales:
        1. Longitud dentro de límites configurados
        2. Caracteres permitidos (sin caracteres especiales problemáticos)
        
        Args:
            username (str): Nombre de usuario a validar
            
        Returns:
            bool: True si el username es válido, False si no cumple algún requisito
        """
        if not (self.settings.username_min_length <= len(username) <= self.settings.username_max_length): # Longitud entre 3 y 50 caracteres
            return False
        if not re.match(r"^[a-zA-Z0-9_.-]+$", username): # Solo letras, números, puntos, guiones y guiones bajos, y al menos un caracter
            return False
        return True # Si se cumplen todas las condiciones, devuelve True