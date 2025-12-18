"""
app/routers/vulnerabilities/vulnerabilities.py - Endpoints de gestión de vulnerabilidades con RBAC.
"""
from typing import Optional
from fastapi import APIRouter, Depends, Request, status, HTTPException, Query
from sqlmodel import Session
from slowapi import Limiter
from slowapi.util import get_remote_address
import logging

from app.models.user import User
from app.models.vulnerability import SeverityLevel, VulnerabilityStatus
from app.models.schemas import (
    VulnerabilityCreate,
    VulnerabilityOut,
    VulnerabilitiesListResponse,
)
from app.core.security import get_current_user
from app.core.database import get_session
from app.core.config import get_settings
from app.core.authorization import authorize
from app.core.policies import VulnerabilityPolicy
from app.services.vulnerability_ser import VulnerabilityService

# Configuración
settings = get_settings()
limiter = Limiter(key_func=get_remote_address)
router = APIRouter()
logger = logging.getLogger(__name__)


def get_vulnerability_service() -> VulnerabilityService:
    """
    Factory para inyección de dependencias de VulnerabilityService.
    
    Returns:
        VulnerabilityService: Instancia del servicio de vulnerabilidades
    """
    return VulnerabilityService()


def get_vulnerability_policy() -> VulnerabilityPolicy:
    """
    Factory para política de vulnerabilidades.
    
    Returns:
        VulnerabilityPolicy: Instancia de la política de autorización
    """
    return VulnerabilityPolicy()


@router.get(
    "/",
    response_model=VulnerabilitiesListResponse,
    summary="Lista vulnerabilidades con paginación",
    description="Endpoint paginado para listar vulnerabilidades usando RBAC.",
)
@limiter.limit(settings.rate_limit_general)
def list_vulnerabilities(
    request: Request,
    skip: int = Query(0, ge=0, description="Número de registros a omitir"),
    limit: int = Query(10, ge=1, le=100, description="Máximo de registros a retornar"),
    severity: Optional[SeverityLevel] = Query(None, description="Filtrar por severidad"),
    vuln_status: Optional[VulnerabilityStatus] = Query(None, description="Filtrar por estado"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    vulnerability_service: VulnerabilityService = Depends(get_vulnerability_service),
    policy: VulnerabilityPolicy = Depends(get_vulnerability_policy),
) -> VulnerabilitiesListResponse:
    """
    Lista vulnerabilidades con paginación usando autorización RBAC.
    
    Cualquier usuario autenticado puede listar vulnerabilidades (según política).
    """
    try:
        # Autorización RBAC (resource_id=0 para operación de lista)
        authorize(policy, "view", current_user, 0, session)
        
        logger.info(f"Usuario {current_user.id} listando vulnerabilidades")
        
        # Obtener vulnerabilidades
        vulnerabilities, total = vulnerability_service.get_vulnerabilities_paginated(
            skip=skip,
            limit=limit,
            severity=severity,
            status=vuln_status,
        )
        
        # Convertir a schema de salida
        vulnerabilities_out = [
            VulnerabilityOut.model_validate(vuln) for vuln in vulnerabilities
        ]
        
        return VulnerabilitiesListResponse(
            vulnerabilities=vulnerabilities_out,
            total=total,
            skip=skip,
            limit=limit,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listando vulnerabilidades: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )


@router.post(
    "/vulnerabilidades",
    response_model=VulnerabilityOut,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nueva vulnerabilidad",
    description="Crea una nueva vulnerabilidad usando RBAC para autorización.",
)
@limiter.limit(settings.rate_limit_sensitive)
def create_vulnerability(
    request: Request,
    vulnerability_data: VulnerabilityCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    vulnerability_service: VulnerabilityService = Depends(get_vulnerability_service),
    policy: VulnerabilityPolicy = Depends(get_vulnerability_policy),
) -> VulnerabilityOut:
    """
    Crea una nueva vulnerabilidad con autorización RBAC.
    
    Solo usuarios con rol ADMIN pueden crear vulnerabilidades.
    """
    try:
        # Autorización RBAC (resource_id=0 para creación)
        authorize(policy, "create", current_user, 0, session)
        
        logger.info(f"Admin {current_user.id} creando vulnerabilidad: {vulnerability_data.title}")
        
        # Crear vulnerabilidad
        vuln = vulnerability_service.create_vulnerability(vulnerability_data, current_user)
        return VulnerabilityOut.model_validate(vuln)
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Validación fallida: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error creando vulnerabilidad: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )


@router.delete(
    "/vulnerabilidades/{vulnerability_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar vulnerabilidad",
    description="Elimina una vulnerabilidad usando RBAC para autorización.",
)
@limiter.limit(settings.rate_limit_sensitive)
def delete_vulnerability(
    request: Request,
    vulnerability_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    vulnerability_service: VulnerabilityService = Depends(get_vulnerability_service),
    policy: VulnerabilityPolicy = Depends(get_vulnerability_policy),
) -> None:
    """
    Elimina una vulnerabilidad con autorización RBAC.
    
    Solo usuarios con rol ADMIN pueden eliminar vulnerabilidades.
    """
    # Validación básica
    if vulnerability_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de vulnerabilidad inválido"
        )
    
    try:
        # Autorización RBAC
        authorize(policy, "delete", current_user, vulnerability_id, session)
        
        # Eliminar vulnerabilidad
        success = vulnerability_service.delete_vulnerability(vulnerability_id, current_user)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vulnerabilidad no encontrada"
            )
        
        logger.info(f"Vulnerabilidad {vulnerability_id} eliminada por admin {current_user.id}")
        return None  # 204 No Content
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error eliminando vulnerabilidad {vulnerability_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )