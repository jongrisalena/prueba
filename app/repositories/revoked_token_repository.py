"""
Repositorio para gestionar tokens revocados
Proporciona métodos para añadir, verificar y limpiar tokens JWT revocados
"""
# Importa Session para manejar la conexión con la base de datos
# Importa select para hacer consultas
from sqlmodel import Session, select
# Importa el modelo de la tabla donde se guardan los tokens revocados
from app.models.token_blacklist import RevokedToken
# Para manejar fechas de expiración o revocación
from datetime import datetime


class RevokedTokenRepository:
    """
    Repositorio para operaciones CRUD(crear, leer, actualizar y borrar) con tokens revocados.
    """
    def __init__(self, session: Session):
        """
        Inicializa el repositorio con una sesión de base de datos.
        
        Args:
            session (Session): Sesión activa de SQLModel para operaciones de BD
        """
        self._session = session # Guarda la sesión de BD en una variable privada del objeto.
    
    def add_token(self, token: str, expires_at: datetime) -> RevokedToken: # Método para añadir un token; recibe token y fecha de expiración; devuelve el objeto creado
        """
        Añade un token a la blacklist de tokens revocados.
        
        Args:
            token (str): Token JWT a revocar
            expires_at (datetime): Fecha de expiración natural del token
            
        Returns:
            RevokedToken: El objeto token revocado creado en la base de datos
        """
        # Crea una instancia de RevokedToken (no guardada aún en BD)
        revoked = RevokedToken( 
            token=token, # Asigna el valor del token recibido al campo token del modelo
            revoked_at=datetime.utcnow(), # Asigna la fecha/hora actual en UTC al campo revoked_at
            expires_at=expires_at # Asigna la fecha de expiración facilitada al campo expires_at
        )
        self._session.add(revoked) # Añade el objeto a la sesión para inserción
        self._session.commit() # Confirma la transacción en la base de datos
        self._session.refresh(revoked) # Actualiza el objeto con los valores de la BD
        return revoked # Devuelve el token revocado creado
    
    def is_revoked(self, token: str) -> bool:
        """
        Verifica si un token ya está en la blacklist de revocados.
        
        Args:
            token (str): Token JWT a verificar
            
        Returns:
            bool: True si el token está revocado, False si no
        """
         # Crea una consulta SQL para buscar el token en la tabla RevokedToken
        statement = select(RevokedToken).where(RevokedToken.token == token)
        result = self._session.exec(statement).first() # Ejecuta la consulta y devuelve el primer resultado (o None si no existe)
        return result is not None # Devuelve True si encontró un registro (está revocado), False si no
    
    def cleanup_expired(self) -> int:
        """
        Elimina tokens expirados de la blacklist para mantener la tabla limpia.
        
        Returns:
            int: Número de tokens expirados que fueron eliminados
        """
        statement = select(RevokedToken).where( # Construye una consulta SELECT para encontrar tokens expirados...
            RevokedToken.expires_at < datetime.utcnow() # ...comparando expires_at con la fecha/hora actual (si es menor, ya expiró)
        )
        expired_tokens = self._session.exec(statement).all() # Ejecuta la consulta y obtiene todos los tokens expirados en una lista
        count = len(expired_tokens) # Cuenta cuántos tokens expirados se encontraron
        
        for token in expired_tokens: # Itera sobre cada token expirado encontrado...
            self._session.delete(token) # ...y lo marca para borrado de la base de datos
        
        self._session.commit() # Confirma la transacción: elimina realmente los registros marcados
        return count # Devuelve el número de tokens que fueron eliminados