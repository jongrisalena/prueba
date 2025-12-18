"""
Modelos Pydantic para validación de datos en la API
Define la estructura, validación y documentación de todos los datos
"""

from datetime import datetime, date
from typing import Optional, List

from pydantic import BaseModel, Field, EmailStr, field_validator
from app.validators.validate_role import ValidateRole
from app.models.vulnerability import SeverityLevel, VulnerabilityStatus


class UserCreate(BaseModel):
    """
    Datos necesarios para crear un nuevo usuario.
    
    Se usa cuando un usuario se registra por primera vez.
    """
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8)


class AuthResponse(BaseModel):
    """
    Respuesta después de una autenticación exitosa.
    """
    id: int
    username: str
    email: str
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    """
    Representación pública de un usuario.
    """
    id: int
    username: str
    email: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    """
    Estructura básica para tokens de autenticación.
    """
    access_token: str
    token_type: str = "bearer"


class MessageCreate(BaseModel):
    """
    Datos necesarios para crear un nuevo mensaje.
    """
    content: str = Field(min_length=1, max_length=500)


class MessageOut(BaseModel):
    """
    Representación pública de un mensaje.
    """
    id: int
    content: str
    owner_id: int

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """
    Datos para actualizar un usuario existente.
    Solo permite cambiar el rol.
    """
    role: str = Field(description="Nuevo rol (user o admin)")

    @field_validator("role")
    def validate_role(cls, v: str) -> str:
        # Normalizar a minúsculas primero
        normalized = v.lower().strip()
        
        # Validar contra valores permitidos (ambos en minúsculas)
        valid_roles = ["user", "admin"]
        if normalized not in valid_roles:
            raise ValueError(f"Rol debe ser uno de: {', '.join(valid_roles)}")
        
        return normalized  # Devuelve minúsculas



class UserListResponse(BaseModel):
    """
    Respuesta paginada para listar usuarios.
    """
    users: List[UserOut]
    total: int
    skip: int
    limit: int



class VulnerabilityBase(BaseModel):
    """Schema base con los 7 campos de vulnerabilidad."""
    
    cve: Optional[str] = Field(
        None,
        max_length=50,
        description="Identificador CVE"
    )
    title: str = Field(
        ...,
        min_length=3,
        max_length=200,
        description="Título de la vulnerabilidad"
    )
    severity: SeverityLevel = Field(
        ...,
        description="Nivel de severidad (CRITICAL/HIGH/MEDIUM/LOW)"
    )
    cvss_score: Optional[float] = Field(
        None,
        ge=0.0,
        le=10.0,
        description="Puntuación CVSS 0-10"
    )
    category: Optional[str] = Field(
        None,
        max_length=200,
        description="Categoría OWASP"
    )


class VulnerabilityCreate(VulnerabilityBase):
    """Schema para creación: no incluye fechas ni ID."""
    pass


class VulnerabilityOut(VulnerabilityBase):
    """Schema de salida: incluye ID, fechas y status."""
    
    id: int
    detected_date: date
    resolved_date: Optional[date] = None
    status: VulnerabilityStatus
    
    class Config:
        from_attributes = True


class VulnerabilitiesListResponse(BaseModel):
    """Respuesta paginada."""
    
    vulnerabilities: list[VulnerabilityOut]
    total: int
    skip: int
    limit: int
