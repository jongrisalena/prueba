"""
app/services/user_service.py - Servicio refactorizado siguiendo SRP.
"""
from typing import Tuple, List, Optional
from fastapi import HTTPException
from sqlmodel import Session, select, func
from app.models.user import User
from app.interfaces.user_repository import UserRepository
from app.validators.validate_id import ValidateID
from app.validators.validate_pagination import ValidatePagination
from app.services.role_service import RoleService


class UserService:
    """Servicio para operaciones CRUD de usuarios."""
    
    def __init__(self, user_repository: UserRepository):
        self._user_repo = user_repository
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Obtiene un usuario por ID sin lanzar excepciones HTTP.
        
        Args:
            user_id: ID del usuario
        
        Returns:
            Optional[User]: Usuario o None si no existe
        
        Raises:
            ValueError: Si ID es inválido
        """
        ValidateID.check_id(user_id, "usuario")
        return self._user_repo.find_by_id(user_id)
    
    def get_user_or_404(self, user_id: int) -> User:
        """
        Obtiene usuario o lanza 404 si no existe.
        
        Args:
            user_id: ID del usuario
        
        Returns:
            User: Usuario encontrado
        
        Raises:
            HTTPException 404: Si usuario no existe
        """
        user = self.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=404,
                detail="Usuario no encontrado"
            )
        return user
    
    def list_users(self, skip: int, limit: int, session: Session) -> Tuple[List[User], int]:
        """
        Lista usuarios con paginación (solo datos, sin lógica de negocio).
        
        Args:
            skip: Offset
            limit: Límite
            session: Sesión de BD
        
        Returns:
            Tuple[List[User], int]: (usuarios, total)
        """
        skip, limit = ValidatePagination.sanitize(skip, limit)
        
        total = session.exec(select(func.count(User.id))).one()
        users = session.exec(select(User).offset(skip).limit(limit)).all()
        
        return (list(users), total)
    
    def update_user_role(
        self,
        user_id: int,
        new_role: str,
        actor: User,
        session: Session
    ) -> User:
        """
        Actualiza rol de usuario con todas las validaciones.
        
        Args:
            user_id: ID del usuario a actualizar
            new_role: Nuevo rol (se normalizará)
            actor: Usuario que realiza la acción
            session: Sesión de BD
        
        Returns:
            User: Usuario actualizado y guardado
        """
        # 1. Obtener usuario objetivo
        target_user = self.get_user_or_404(user_id)
        
        # 2. Validar si puede cambiar el rol (RoleService se encarga)
        RoleService.can_change_role(actor, target_user, new_role)
        
        # 3. Normalizar y actualizar rol
        normalized_role = RoleService.normalize_role(new_role)
        target_user.role = normalized_role
        
        # 4. Guardar cambios
        session.add(target_user)
        session.commit()
        session.refresh(target_user)
        
        return target_user
    
    def delete_user(
        self,
        user_id: int,
        actor: User,
        session: Session
    ) -> bool:
        """
        Elimina un usuario con validaciones.
        
        Args:
            user_id: ID del usuario a eliminar
            actor: Usuario que realiza la acción
            session: Sesión de BD
        
        Returns:
            bool: True si se eliminó
        
        Raises:
            HTTPException: Con motivo específico si falla
        """
        # 1. Obtener usuario objetivo
        target_user = self.get_user_or_404(user_id)
        
        # 2. Validar que no sea auto-eliminación
        if actor.id == target_user.id:
            raise HTTPException(
                status_code=400,
                detail="No puedes eliminarte a ti mismo"
            )
        
        # 3. Eliminar
        session.delete(target_user)
        session.commit()
        
        return True