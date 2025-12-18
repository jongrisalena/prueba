"""
Valida que las contraseñas cumplan los requisitos mínimos de seguridad
Implimenta varios controles para asegurar la robustez de las contraseñas
"""
import re # Importa módulo para expresiones regulares
from app.core.config import get_settings # Importa función para obtener configuración

class ValidateSecurePassword:  
    """
    Validador de seguridad de contraseñas.
    
    Verifica que las contraseñas cumplan con políticas de seguridad
    establecidas para prevenir ataques comunes.
    """
    def __init__(self):
        """
        Inicializa el validador con configuración y listas de contraseñas débiles.
        """
        self.settings = get_settings() # Obtiene configuración de la aplicación
        # Lista de contraseñas comunes que deben ser rechazadas por seguridad
        self.common_passwords = {
            "Password1!", "Qwerty1234!", "Contraseña123!", "Admin123!", "Test1234!",
            "Clave1234?", "MiContra123!", "Admin2025#", "User1234$", "Abcde4321@"
        }
    
    def check_password(self, password: str, username: str = "", email: str = "") -> bool:
        """
        Valida que la contraseña cumpla requisitos mínimos de seguridad.
        
        Realiza múltiples verificaciones:
        1. Longitud mínima
        2. Caracteres distintos (mayúsculas, minúsculas, números, especiales)
        3. No ser una contraseña común
        4. No contener información personal (username, email)
        
        Args:
            password (str): Contraseña a validar
            username (str): Nombre de usuario (opcional, para verificar no repetición)
            email (str): Email del usuario (opcional, para verificar no repetición)
            
        Returns:
            bool: True si la contraseña es segura, False si no cumple algún requisito
        """
        if len(password) < self.settings.password_min_length: # Al menos más de 8 caracteres
            return False
        if not re.search(r"[A-Z]", password): # Al menos una letra mayúscula
            return False
        if not re.search(r"[a-z]", password): # Al menos una letra minúscula
            return False
        if not re.search(r"\d", password): # Al menos un número
            return False
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\\/~`';]", password): # Al menos un caracter especial (de los incluidos en la lista)
            return False
        if password in self.common_passwords: # No debe ser una contraseña común
            return False
        if username and username.lower() in password.lower(): # No debe contener el nombre de usuario
            return False
        if email and email.split('@')[0].lower() in password.lower(): # No debe contener el email
            return False
        return True # Si se cumplen todas las condiciones, devuelve True