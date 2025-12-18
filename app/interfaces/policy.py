"""
Interfaz para políticas de autorización
"""
from typing import Protocol
from sqlmodel import Session
from app.models.user import User


class Policy(Protocol):
    """Protocol para políticas de autorización"""
    
    def can_view(self, current_user: User, resource_id: int, session: Session) -> bool:
        """Verifica si el usuario puede VER el recurso"""
        ...
    
    def can_edit(self, current_user: User, resource_id: int, session: Session) -> bool:
        """Verifica si el usuario puede EDITAR el recurso"""
        ...
    
    def can_delete(self, current_user: User, resource_id: int, session: Session) -> bool:
        """Verifica si el usuario puede ELIMINAR el recurso"""
        ...