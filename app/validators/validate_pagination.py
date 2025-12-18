"""
Validador de paginación.
"""
from typing import Tuple


class ValidatePagination:
    """Valida y sanitiza parámetros de paginación"""
    
    MAX_LIMIT = 500
    DEFAULT_LIMIT = 100
    
    @staticmethod
    def sanitize(skip: int, limit: int) -> Tuple[int, int]:
        """
        Valida y sanitiza parámetros de paginación.
        
        Args:
            skip: Registros a saltar
            limit: Máximo de registros
        
        Returns:
            Tuple[int, int]: (skip_sanitizado, limit_sanitizado)
        """
        # Sanitizar skip (no puede ser negativo)
        skip = max(0, skip)
        
        # Sanitizar limit (entre 1 y MAX_LIMIT)
        if limit < 1:
            limit = ValidatePagination.DEFAULT_LIMIT
        elif limit > ValidatePagination.MAX_LIMIT:
            limit = ValidatePagination.MAX_LIMIT
        
        return (skip, limit)