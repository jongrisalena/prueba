"""
Tabla para almacenar tokens revocados (blacklist)
Permite invalidar tokens JWT antes de su expiración natural
"""
from sqlmodel import SQLModel, Field # Importa SQLModel para modelos y Field para definir columnas
from datetime import datetime # Importa datetime para manejar fechas y horas
from typing import Optional # Importa Optional para campos que pueden ser None


class RevokedToken(SQLModel, table=True): 
    """
    Modelo que representa tokens JWT revocados en el sistema.
    
    Esta tabla actúa como una blacklist para tokens que han sido
    invalidados antes de su expiración natural.
    """
    # Hereda de SQLModel, será una tabla real en la base de datos, con este modelo
    id: Optional[int] = Field(default=None, primary_key=True) # Columna id, clave primaria de la clave, y puede estar vacía al crearlo (la base de datos lo genera)
    token: str = Field(unique=True, index=True) # Field configura como debe ser el campo en la tabla, no puede repetirse (unique) y se indexa para búsquedas rápidas
    revoked_at: datetime = Field(default_factory=datetime.utcnow) # Fecha y hora en que se revocó el token
    expires_at: datetime  # Para limpiar tokens expirados automáticamente, guarda la fecha en la que expira