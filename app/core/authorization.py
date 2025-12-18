"""
Sistema de autorización centralizado.
"""
from fastapi import HTTPException
from sqlmodel import Session
from app.models.user import User
from app.interfaces.policy import Policy


def authorize(
    policy: Policy,
    action: str,
    current_user: User,
    resource_id: int,
    session: Session
) -> None:
    """
    Verifica autorización usando una política.
    
    Args:
        policy: Instancia de política (UserPolicy, etc.)
        action: Acción a verificar ("view", "edit", "delete", "create")
        current_user: Usuario haciendo la petición
        resource_id: ID del recurso (0 para operaciones de creación)
        session: Sesión de BD
    
    Raises:
        ValueError: Si acción no está soportada
        HTTPException 403: Si no tiene permisos
    """
    # Mapeo COMPLETO de acciones a métodos
    action_methods = {
        "view": policy.can_view,
        "edit": policy.can_edit,
        "delete": policy.can_delete,
        "create": policy.can_create  #
    }
    
    if action not in action_methods:
        raise ValueError(f"Acción inválida: {action}")
    
    # Ejecutar verificación
    can_perform = action_methods[action](current_user, resource_id, session)
    
    if not can_perform:
        raise HTTPException(
            status_code=403,
            detail="No tienes permisos para realizar esta acción"
        )
