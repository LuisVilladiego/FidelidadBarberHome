from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import logging

from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.schemas import PQRCreate, PQRUpdate, PQRResponse
from app.models import User, UserRole, PQR, PQRStatus
from app.api.v1.endpoints.auth import get_current_active_user, get_admin_user
from app.services.sms_service import SMSService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=PQRResponse)
async def create_pqrs(
    pqrs_data: PQRCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Crear nueva PQRS"""
    pqrs = PQR(
        user_id=current_user.id,
        type=pqrs_data.type,
        title=pqrs_data.title,
        message=pqrs_data.message
    )
    
    db.add(pqrs)
    db.commit()
    db.refresh(pqrs)
    
    # Enviar notificación SMS
    try:
        await SMSService.send_pqrs_notification(current_user.phone, str(pqrs.id))
    except Exception as e:
        logger.error(f"Error enviando SMS PQRS: {e}")
    
    logger.info(f"PQRS creada por usuario {current_user.id}: {pqrs.id}")
    return pqrs


@router.get("/", response_model=List[PQRResponse])
async def get_user_pqrs(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Obtener PQRS del usuario actual"""
    pqrs = db.query(PQR).filter(
        PQR.user_id == current_user.id
    ).order_by(PQR.created_at.desc()).offset(skip).limit(limit).all()
    
    return pqrs


@router.get("/{pqrs_id}", response_model=PQRResponse)
async def get_pqrs(
    pqrs_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Obtener PQRS por ID"""
    pqrs = db.query(PQR).filter(
        PQR.id == pqrs_id,
        PQR.user_id == current_user.id
    ).first()
    
    if not pqrs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PQRS no encontrada"
        )
    
    return pqrs


# Endpoints para administradores
@router.get("/admin/all", response_model=List[PQRResponse])
async def get_all_pqrs(
    skip: int = 0,
    limit: int = 100,
    status: PQRStatus = None,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener todas las PQRS (solo administradores)"""
    query = db.query(PQR)
    
    if status:
        query = query.filter(PQR.status == status)
    
    pqrs = query.order_by(PQR.created_at.desc()).offset(skip).limit(limit).all()
    return pqrs


@router.put("/{pqrs_id}", response_model=PQRResponse)
async def update_pqrs(
    pqrs_id: str,
    pqrs_update: PQRUpdate,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Actualizar PQRS (solo administradores)"""
    pqrs = db.query(PQR).filter(PQR.id == pqrs_id).first()
    if not pqrs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PQRS no encontrada"
        )
    
    update_data = pqrs_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(pqrs, field, value)
    
    # Si se está respondiendo, marcar como respondido
    if pqrs_update.response:
        from datetime import datetime, timezone
        pqrs.responded_by = admin_user.id
        pqrs.responded_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(pqrs)
    
    logger.info(f"PQRS actualizada por admin {admin_user.id}: {pqrs.id}")
    return pqrs


@router.get("/admin/stats")
async def get_pqrs_stats(
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener estadísticas de PQRS (solo administradores)"""
    total_pqrs = db.query(PQR).count()
    open_pqrs = db.query(PQR).filter(PQR.status == PQRStatus.OPEN).count()
    in_progress_pqrs = db.query(PQR).filter(PQR.status == PQRStatus.IN_PROGRESS).count()
    resolved_pqrs = db.query(PQR).filter(PQR.status == PQRStatus.RESOLVED).count()
    closed_pqrs = db.query(PQR).filter(PQR.status == PQRStatus.CLOSED).count()
    
    return {
        "total": total_pqrs,
        "open": open_pqrs,
        "in_progress": in_progress_pqrs,
        "resolved": resolved_pqrs,
        "closed": closed_pqrs
    }



