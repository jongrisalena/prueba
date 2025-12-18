"""
app/routers/users/users.py - Endpoints para gestión de usuarios
"""
from typing import Optional
from fastapi import APIRouter, Depends, Request, status, HTTPException, Query
from sqlmodel import Session
from slowapi import Limiter
from slowapi.util import get_remote_address
import logging

from app.models.user import User
from app.models.schemas import UserOut, UserUpdate, UserListResponse
from app.core.security import get_current_user
from app.core.database import get_session
from app.core.config import get_settings
from app.core.authorization import authorize
from app.core.policies import UserPolicy
from app.services.user_service import UserService
from app.repositories.sqlmodel_user_repository import SQLModelUserRepository

# Configuración básica
settings = get_settings()                    # Obtiene configuración desde .env
limiter = Limiter(key_func=get_remote_address)  # Inicializa rate limiter
router = APIRouter()                         # Crea router FastAPI
logger = logging.getLogger(__name__)         # Logger para este módulo


def get_user_service(session: Session = Depends(get_session)) -> UserService:
    """
    Factory para crear instancia de UserService.
    
    Args:
        session: Sesión de base de datos inyectada por FastAPI
    
    Returns:
        UserService: Instancia configurada del servicio
    """
    user_repo = SQLModelUserRepository(session)  # Crea repositorio
    return UserService(user_repository=user_repo)  # Retorna servicio


def get_user_policy() -> UserPolicy:
    """
    Factory para política de usuarios.
    
    Returns:
        UserPolicy: Instancia de la política RBAC
    """
    return UserPolicy()  # Retorna nueva instancia


@router.get("/", response_model=UserListResponse)
@limiter.limit(settings.rate_limit_general)
def list_users(
    request: Request,
    skip: int = Query(0, ge=0, description="Offset (default 0)"),
    limit: int = Query(100, ge=1, le=500, description="Límite (default 100, max 500)"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    user_service: UserService = Depends(get_user_service),
    policy: UserPolicy = Depends(get_user_policy),
) -> UserListResponse:
    """
    Lista usuarios con paginación (solo ADMIN).
    
    Args:
        request: Objeto request HTTP
        skip: Número de registros a saltar
        limit: Máximo de registros a retornar
        current_user: Usuario autenticado (inyectado)
        session: Sesión de BD (inyectada)
        user_service: Servicio de usuarios (inyectado)
        policy: Política RBAC (inyectada)
    
    Returns:
        UserListResponse: Lista paginada de usuarios
    
    Raises:
        HTTPException 403: Si no es ADMIN
        HTTPException 500: Error interno
    """
    try:
        # 1. Autorización RBAC
        authorize(policy, "view", current_user, 0, session)
        
        # 2. Log de auditoría
        logger.info(f"Usuario {current_user.id} listando usuarios")
        
        # 3. Obtener datos
        users, total = user_service.list_users(skip, limit, session)
        
        # 4. Convertir a schema de salida
        users_out = [UserOut.model_validate(user) for user in users]
        
        # 5. Retornar respuesta
        return UserListResponse(
            users=users_out,
            total=total,
            skip=skip,
            limit=limit
        )
        
    except HTTPException:
        raise  # Re-lanzar excepciones HTTP conocidas
    except Exception as e:
        # 6. Manejo seguro de errores
        logger.error(f"Error listando usuarios: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )


@router.get("/{user_id}", response_model=UserOut)
@limiter.limit(settings.rate_limit_general)
def get_user_detail(
    request: Request,
    user_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    user_service: UserService = Depends(get_user_service),
    policy: UserPolicy = Depends(get_user_policy),
) -> UserOut:
    """
    Obtiene detalle de un usuario específico.
    
    ADMIN puede ver cualquier usuario, USER solo su propio perfil.
    
    Args:
        user_id: ID del usuario a consultar
    
    Returns:
        UserOut: Datos del usuario
    
    Raises:
        HTTPException 403: Sin permisos
        HTTPException 404: Usuario no existe
        HTTPException 500: Error interno
    """
    try:
        # 1. Autorización RBAC
        authorize(policy, "view", current_user, user_id, session)
        
        # 2. Obtener usuario
        user = user_service.get_user_or_404(user_id)
        
        # 3. Log de auditoría
        logger.info(f"Usuario {current_user.id} accedió a detalle de usuario {user_id}")
        
        # 4. Retornar datos
        return UserOut.model_validate(user)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error obteniendo usuario {user_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )


@router.put("/{user_id}", response_model=UserOut)
@limiter.limit(settings.rate_limit_sensitive)
def update_user_role(
    request: Request,
    user_id: int,
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    user_service: UserService = Depends(get_user_service),
    policy: UserPolicy = Depends(get_user_policy),
) -> UserOut:
    """
    Actualiza rol de un usuario (solo ADMIN).
    
    ADMIN no puede cambiar su propio rol.
    
    Args:
        user_id: ID del usuario a actualizar
        user_update: Datos con nuevo rol
    
    Returns:
        UserOut: Usuario actualizado
    
    Raises:
        HTTPException 400: Rol inválido o auto-modificación
        HTTPException 403: Sin permisos ADMIN
        HTTPException 404: Usuario no existe
        HTTPException 500: Error interno
    """
    try:
        # 1. Autorización RBAC
        authorize(policy, "edit", current_user, user_id, session)
        
        # 2. Actualizar rol (servicio maneja validaciones)
        user = user_service.update_user_role(
            user_id, 
            user_update.role, 
            current_user, 
            session
        )
        
        # 3. Log de auditoría
        logger.info(f"Usuario {current_user.id} actualizó rol de usuario {user_id}")
        
        # 4. Retornar usuario actualizado
        return UserOut.model_validate(user)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error actualizando usuario {user_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
@limiter.limit(settings.rate_limit_sensitive)
def delete_user(
    request: Request,
    user_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    user_service: UserService = Depends(get_user_service),
    policy: UserPolicy = Depends(get_user_policy),
) -> None:
    """
    Elimina un usuario (solo ADMIN).
    
    ADMIN no puede eliminarse a sí mismo.
    
    Args:
        user_id: ID del usuario a eliminar
    
    Returns:
        None: 204 No Content
    
    Raises:
        HTTPException 400: Auto-eliminación
        HTTPException 403: Sin permisos ADMIN
        HTTPException 404: Usuario no existe
        HTTPException 500: Error interno
    """
    try:
        # 1. Autorización RBAC
        authorize(policy, "delete", current_user, user_id, session)
        
        # 2. Eliminar usuario (servicio maneja validaciones)
        user_service.delete_user(user_id, current_user, session)
        
        # 3. Log de auditoría (warning por ser operación destructiva)
        logger.warning(f"Usuario {user_id} eliminado por admin {current_user.id}")
        
        # 4. Retornar 204 No Content
        return None
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error eliminando usuario {user_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )
