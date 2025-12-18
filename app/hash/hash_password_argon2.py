"""
Hasher de contraseñas con Argon2
Convierte contraseñas en hashes seguros que no se pueden deshashear
Y verifica contraseñas contras sus hashes
"""
from passlib.context import CryptContext # Herramienta para manejar contraseñas

class Argon2PasswordHasher:
    """
    Clase para manejar el hashing de contraseñas usando Argon2.
    """
    def __init__(self):
        """
        Inicializa el hasher con Argon2 como método de encriptación.
        
        Configura el contexto para usar solo Argon2 y marcar otros métodos como obsoletos.
        """
        # Crea el contexto de encriptación usando solo Argon2, y marca otros métodos como obsoletos
        self._context = CryptContext(schemes=["argon2"], deprecated="auto")
    
    def hash(self, password: str) -> str:
        """
        Convierte una contraseña en texto plano a un hash seguro.
        
        Args:
            password (str): La contraseña en texto normal que el usuario escribió
            
        Returns:
            str: El hash (código encriptado) de la contraseña
        """
        # Devuelve el hash de la contraseña usando Argon2
        return self._context.hash(password)
    
    def verify(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verifica si una contraseña en texto plano coincide con su hash guardado.
        
        Args:
            plain_password (str): La contraseña que el usuario está intentando (en texto normal)
            hashed_password (str): El hash guardado en la base de datos
            
        Returns:
            bool: True si la contraseña es correcta, False si no
        """
        # Compara la contraseña del usuario con el hash guardado y devuelve si coinciden o no
        return self._context.verify(plain_password, hashed_password)