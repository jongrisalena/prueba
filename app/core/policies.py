"""
app/core/policies.py - Políticas de autorización RBAC para todos los recursos.

Este módulo implementa el patrón de políticas para control de acceso basado en roles
y atributos (RBAC/ABAC) siguiendo el principio de mínimo privilegio.
"""
from sqlmodel import Session
from app.models.user import User
from typing import Optional, List


class Policy:
    """Interfaz base para todas las políticas de autorización."""
    
    def can_view(self, current_user: User, resource_id: int, session: Session) -> bool:
        """Determina si el usuario puede ver un recurso."""
        raise NotImplementedError
    
    def can_edit(self, current_user: User, resource_id: int, session: Session) -> bool:
        """Determina si el usuario puede editar un recurso."""
        raise NotImplementedError
    
    def can_delete(self, current_user: User, resource_id: int, session: Session) -> bool:
        """Determina si el usuario puede eliminar un recurso."""
        raise NotImplementedError
    
    def can_create(self, current_user: User, resource_id: int, session: Session) -> bool:
        """Determina si el usuario puede crear un recurso."""
        raise NotImplementedError


class UserPolicy(Policy):
    """
    Política de autorización para operaciones con usuarios.
    
    Implementa RBAC con las siguientes reglas:
    - ADMIN: Acceso completo a todos los usuarios (excepto auto-modificación)
    - USER: Solo acceso a su propio perfil para visualización
    """
    
    def can_view(self, current_user: User, resource_id: int, session: Session) -> bool:
        """
        Determina si current_user puede ver usuario(s).
        
        Args:
            current_user: Usuario autenticado
            resource_id: ID del usuario a ver (0 para lista general)
            session: Sesión de base de datos
            
        Returns:
            bool: True si tiene permisos, False en caso contrario
            
        Reglas:
            - Para lista (resource_id=0): Solo ADMIN puede listar todos los usuarios
            - Para usuario específico: ADMIN ve todo, USER solo ve su propio perfil
        """
        # Caso 1: Listar todos los usuarios (operación general)
        if resource_id == 0:
            return current_user.role == "ADMIN"
        
        # Caso 2: Ver usuario específico
        if current_user.role == "ADMIN":
            return True
        
        # Usuario regular solo puede ver su propio perfil
        return current_user.id == resource_id
    
    def can_edit(self, current_user: User, resource_id: int, session: Session) -> bool:
        """
        Determina si current_user puede editar el rol de un usuario.
        
        Args:
            current_user: Usuario autenticado
            resource_id: ID del usuario a editar
            session: Sesión de base de datos
            
        Returns:
            bool: True si tiene permisos, False en caso contrario
            
        Reglas:
            - Solo ADMIN puede editar roles
            - ADMIN no puede editar su propio rol (prevenir lockout)
        """
        # Solo ADMIN puede editar roles
        if current_user.role != "ADMIN":
            return False
        
        # ADMIN no puede editar su propio rol
        return current_user.id != resource_id
    
    def can_delete(self, current_user: User, resource_id: int, session: Session) -> bool:
        """
        Determina si current_user puede eliminar un usuario.
        
        Args:
            current_user: Usuario autenticado
            resource_id: ID del usuario a eliminar
            session: Sesión de base de datos
            
        Returns:
            bool: True si tiene permisos, False en caso contrario
            
        Reglas:
            - Solo ADMIN puede eliminar usuarios
            - ADMIN no puede eliminarse a sí mismo (prevenir pérdida de acceso)
        """
        # Solo ADMIN puede eliminar usuarios
        if current_user.role != "ADMIN":
            return False
        
        # ADMIN no puede eliminarse a sí mismo
        return current_user.id != resource_id
    
    def can_create(self, current_user: User, resource_id: int, session: Session) -> bool:
        """
        Determina si current_user puede crear usuarios.
        
        Nota: La creación de usuarios generalmente es pública (register)
        pero este método existe para consistencia con la interfaz.
        
        Args:
            current_user: Usuario autenticado (o None para register público)
            resource_id: No aplica para creación (se ignora)
            session: Sesión de base de datos
            
        Returns:
            bool: Siempre True (registro es público)
        """
        # El registro (/register) es público, no requiere autorización
        return True


class VulnerabilityPolicy(Policy):
    """
    Política de autorización para operaciones con vulnerabilidades.
    
    Implementa control de acceso con las siguientes reglas:
    - ADMIN: Acceso completo (CRUD)
    - USER: Solo lectura de vulnerabilidades públicas
    """
    
    def can_view(self, current_user: User, resource_id: int, session: Session) -> bool:
        """
        Determina si current_user puede ver vulnerabilidades.
        
        Args:
            current_user: Usuario autenticado
            resource_id: ID de la vulnerabilidad (0 para lista general)
            session: Sesión de base de datos
            
        Returns:
            bool: True si tiene permisos, False en caso contrario
            
        Reglas:
            - ADMIN: Ve todas las vulnerabilidades
            - USER: Ve todas las vulnerabilidades (en este diseño simplificado)
        """
        # Cualquier usuario autenticado puede ver vulnerabilidades
        return current_user is not None and current_user.id is not None
    
    def can_create(self, current_user: User, resource_id: int, session: Session) -> bool:
        """
        Determina si current_user puede crear vulnerabilidades.
        
        Args:
            current_user: Usuario autenticado
            resource_id: No aplica para creación (se ignora)
            session: Sesión de base de datos
            
        Returns:
            bool: True si tiene permisos, False en caso contrario
            
        Reglas:
            - Solo ADMIN puede crear vulnerabilidades
        """
        return current_user.role == "ADMIN"
    
    def can_edit(self, current_user: User, resource_id: int, session: Session) -> bool:
        """
        Determina si current_user puede editar vulnerabilidades.
        
        Nota: En esta versión, no hay edición de vulnerabilidades.
        
        Args:
            current_user: Usuario autenticado
            resource_id: ID de la vulnerabilidad a editar
            session: Sesión de base de datos
            
        Returns:
            bool: False (operación no permitida en esta versión)
        """
        return False  # No hay edición de vulnerabilidades en esta versión
    
    def can_delete(self, current_user: User, resource_id: int, session: Session) -> bool:
        """
        Determina si current_user puede eliminar vulnerabilidades.
        
        Args:
            current_user: Usuario autenticado
            resource_id: ID de la vulnerabilidad a eliminar
            session: Sesión de base de datos
            
        Returns:
            bool: True si tiene permisos, False en caso contrario
            
        Reglas:
            - Solo ADMIN puede eliminar vulnerabilidades
        """
        return current_user.role == "ADMIN"