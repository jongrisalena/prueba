"""
Validador de IDs.
"""
from fastapi import HTTPException


class ValidateID:
    """Valida que IDs sean positivos"""
    
    @staticmethod
    def check_id(id_value: int, resource_name: str = "recurso") -> None:
        """
        Valida que un ID sea positivo.
        
        Args:
            id_value: ID a validar
            resource_name: Nombre del recurso (para mensajes)
        
        Raises:
            HTTPException 400: Si ID <= 0
        """
        if id_value <= 0:
            raise HTTPException(
                status_code=400,
                detail=f"ID de {resource_name} inválido"
            )