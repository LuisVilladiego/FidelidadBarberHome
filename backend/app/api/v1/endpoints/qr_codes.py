from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import logging

from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.services.points_service import PointsService, QRCodeService
from app.schemas import (
    WalletResponse, TransactionResponse, QRCodeScan, QRCodeCreate,
    QRCodeResponse, TransactionCreate
)
from app.models import User, UserRole
from app.api.v1.endpoints.auth import get_current_active_user, get_admin_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/wallet", response_model=WalletResponse)
async def get_wallet(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Obtener billetera del usuario actual"""
    wallet = PointsService.get_wallet(db, current_user.id)
    return wallet


@router.get("/transactions", response_model=List[TransactionResponse])
async def get_transactions(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Obtener transacciones del usuario actual"""
    transactions = PointsService.get_transactions(db, current_user.id, skip, limit)
    return transactions


@router.get("/stats")
async def get_transaction_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Obtener estadísticas de transacciones del usuario"""
    stats = PointsService.get_transaction_stats(db, current_user.id)
    return stats


@router.post("/scan-qr", response_model=TransactionResponse)
async def scan_qr_code(
    qr_scan: QRCodeScan,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Escanear código QR y acreditar puntos"""
    try:
        transaction = QRCodeService.scan_qr_code(db, qr_scan, current_user.id)
        
        # Enviar notificación SMS (opcional)
        from app.services.sms_service import SMSService
        await SMSService.send_points_notification(
            current_user.phone,
            transaction.amount,
            "Puntos acreditados por escanear QR"
        )
        
        logger.info(f"QR escaneado por usuario {current_user.id}: {qr_scan.code}")
        return transaction
        
    except Exception as e:
        logger.error(f"Error escaneando QR: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/redeem", response_model=TransactionResponse)
async def redeem_points(
    transaction_data: TransactionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Redimir puntos"""
    try:
        transaction = PointsService.redeem_points(
            db,
            current_user.id,
            transaction_data.amount,
            transaction_data.description,
            transaction_data.metadata
        )
        
        # Enviar notificación SMS
        from app.services.sms_service import SMSService
        await SMSService.send_points_notification(
            current_user.phone,
            transaction_data.amount,
            "Puntos redimidos"
        )
        
        logger.info(f"Puntos redimidos por usuario {current_user.id}: {transaction_data.amount}")
        return transaction
        
    except Exception as e:
        logger.error(f"Error redimiendo puntos: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# Endpoints para administradores
@router.post("/qr-codes", response_model=QRCodeResponse)
async def create_qr_code(
    qr_data: QRCodeCreate,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Crear nuevo código QR (solo administradores)"""
    try:
        qr_code = QRCodeService.create_qr_code(db, qr_data, admin_user.id)
        return qr_code
    except Exception as e:
        logger.error(f"Error creando QR: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/qr-codes", response_model=List[QRCodeResponse])
async def get_qr_codes(
    skip: int = 0,
    limit: int = 100,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener códigos QR emitidos (solo administradores)"""
    qr_codes = QRCodeService.get_user_qr_codes(db, admin_user.id, skip, limit)
    return qr_codes


@router.get("/qr-codes/{qr_id}", response_model=QRCodeResponse)
async def get_qr_code(
    qr_id: str,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener código QR por ID (solo administradores)"""
    try:
        qr_code = QRCodeService.get_qr_code_by_id(db, qr_id)
        return qr_code
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=e.message
        )



