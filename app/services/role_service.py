"""
app/services/role_service.py - Servicio específico para manejo de roles.
"""
from typing import Optional
from fastapi import HTTPException
from app.models.user import User
from app.validators.validate_role import ValidateRole


class RoleService:
    """Servicio dedicado a lógica de roles."""
    
    @staticmethod
    def normalize_role(role: str) -> str:
        """
        Normaliza un rol a formato estándar (mayúsculas).
        
        Args:
            role: Rol a normalizar
        
        Returns:
            str: Rol normalizado (ADMIN o USER)
        
        Raises:
            ValueError: Si el rol no es válido
        """
        if not role:
            return "USER"
        
        normalized = role.strip().upper()
        ValidateRole.check_role(normalized)  # Valida contra USER/ADMIN
        
        return normalized
    
    @staticmethod
    def can_change_role(actor: User, target_user: User, new_role: str) -> bool:
        """
        Verifica si un usuario puede cambiar el rol de otro.
        
        Args:
            actor: Usuario que intenta cambiar el rol
            target_user: Usuario cuyo rol se cambiará
            new_role: Nuevo rol propuesto
        
        Returns:
            bool: True si está permitido
        
        Raises:
            HTTPException: Con motivo específico si no está permitido
        """
        # 1. Solo ADMIN puede cambiar roles
        if RoleService.normalize_role(actor.role) != "ADMIN":
            raise HTTPException(
                status_code=403,
                detail="Solo administradores pueden cambiar roles"
            )
        
        # 2. No puede cambiar su propio rol (prevenir lockout)
        if actor.id == target_user.id:
            raise HTTPException(
                status_code=400,
                detail="No puedes cambiar tu propio rol"
            )
        
        # 3. Validar que el nuevo rol sea válido
        try:
            RoleService.normalize_role(new_role)
        except ValueError as e:
            raise HTTPException(
                status_code=400,
                detail=str(e)
            )
        
        return True