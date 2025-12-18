"""
Validador de roles.
"""
from fastapi import HTTPException


class ValidateRole:
    """Valida que roles sean válidos"""
    
    VALID_ROLES = ["user", "admin"] 
    
    @staticmethod
    def check_role(role: str) -> bool:
        """
        Valida que un rol sea válido.
        
        Args:
            role: Rol a validar
        
        Returns:
            bool: True si válido
        
        Raises:
            HTTPException 400: Si rol inválido
        """
        normalized_role = role.strip().lower()  # Añade .lower() también
        
        if normalized_role not in ValidateRole.VALID_ROLES:
            raise HTTPException(
                status_code=400,
                detail=f"Rol debe ser uno de: {', '.join(ValidateRole.VALID_ROLES)}"
            )
        
        return True
