from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import logging

from app.core.database import get_db
from app.core.config import settings
from app.core.exceptions import NotFoundError
from app.services.points_service import PointsService, QRCodeService
from app.schemas import (
    WalletResponse, TransactionResponse, QRCodeScan, QRCodeCreate,
    QRCodeResponse, TransactionCreate, QRCodeStatsResponse
)
from app.models import User, UserRole
from app.api.v1.endpoints.auth import get_current_active_user, get_admin_user
from app.utils.error_messages import UserFriendlyError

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
    try:
        transactions = PointsService.get_transactions(db, current_user.id, skip, limit)
        
        # Serializar transacciones manualmente para asegurar compatibilidad
        from app.schemas import TransactionResponse
        from decimal import Decimal
        
        transaction_responses = []
        for transaction in transactions:
            # Mapear metadata_json a metadata
            metadata_value = transaction.metadata_json if hasattr(transaction, 'metadata_json') else None
            
            transaction_response = TransactionResponse(
                id=transaction.id,
                wallet_id=transaction.wallet_id,
                user_id=transaction.user_id,
                type=transaction.type,
                amount=Decimal(str(transaction.amount)) if transaction.amount else Decimal('0'),
                description=transaction.description,
                metadata=metadata_value,
                created_at=transaction.created_at
            )
            transaction_responses.append(transaction_response)
        
        return transaction_responses
    except Exception as e:
        logger.error(f"Error obteniendo transacciones: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al obtener transacciones: {str(e)}" if settings.DEBUG else "Error al obtener transacciones"
        )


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
        logger.info(f"Intentando escanear QR: {qr_scan.code} por usuario {current_user.id}")
        transaction = QRCodeService.scan_qr_code(db, qr_scan, current_user.id)
        
        # Obtener saldo actualizado de la billetera para incluir en el SMS
        wallet = PointsService.get_wallet(db, current_user.id)
        current_balance = float(wallet.balance)
        amount_value = float(transaction.amount) if hasattr(transaction.amount, '__float__') else transaction.amount
        
        # Enviar notificación SMS (opcional, no bloquea si falla)
        try:
            from app.services.sms_service import sms_service
            await sms_service.send_points_notification(
                phone=current_user.phone,
                amount=amount_value,
                action="Puntos acreditados por escanear código QR",
                current_balance=current_balance,
                description=transaction.description
            )
            logger.info(f"✅ SMS de notificación enviado a {current_user.phone}")
        except Exception as sms_error:
            logger.warning(f"⚠️  Error enviando SMS (no crítico): {sms_error}")
        
        # Enviar notificación por email (opcional, no bloquea si falla)
        try:
            from app.services.email_service import email_service
            await email_service.send_points_notification_email(
                email=current_user.email,
                name=f"{current_user.first_name} {current_user.last_name}",
                amount=amount_value,
                current_balance=current_balance,
                description=transaction.description
            )
            logger.info(f"✅ Email de notificación enviado a {current_user.email}")
        except Exception as email_error:
            logger.warning(f"⚠️  Error enviando email (no crítico): {email_error}")
        
        logger.info(f"QR escaneado exitosamente: {qr_scan.code} por usuario {current_user.id}. Puntos acreditados: {transaction.amount}")
        
        # Serializar manualmente para asegurar compatibilidad
        from app.schemas import TransactionResponse
        from decimal import Decimal
        
        # Convertir Decimal a float para serialización JSON
        amount_value = float(transaction.amount) if isinstance(transaction.amount, Decimal) else transaction.amount
        
        transaction_response = TransactionResponse(
            id=transaction.id,
            wallet_id=transaction.wallet_id,
            user_id=transaction.user_id,
            type=transaction.type,
            amount=Decimal(str(amount_value)),  # Pydantic manejará la conversión
            description=transaction.description,
            metadata=transaction.metadata_json,  # Mapear metadata_json a metadata
            created_at=transaction.created_at
        )
        
        logger.info(f"Respuesta de transacción preparada: ID={transaction_response.id}, Amount={transaction_response.amount}")
        return transaction_response
        
    except HTTPException:
        # Re-lanzar HTTPException sin modificar
        raise
    except Exception as e:
        logger.error(f"Error escaneando QR: {e}", exc_info=True)
        error_message = str(e).lower()
        
        # Determinar el tipo de error y usar mensaje amigable
        if "no encontrado" in error_message or "not found" in error_message:
            detail = UserFriendlyError.QR_NOT_FOUND
        elif "ya fue utilizado" in error_message or "used" in error_message or "already used" in error_message:
            detail = UserFriendlyError.QR_ALREADY_USED
        elif "expirado" in error_message or "expired" in error_message:
            detail = UserFriendlyError.QR_EXPIRED
        elif "inactivo" in error_message or "inactive" in error_message:
            detail = UserFriendlyError.QR_INACTIVE
        elif "límite" in error_message or "limit" in error_message or "máximo" in error_message:
            detail = UserFriendlyError.QR_LIMIT_REACHED
        elif "propio código" in error_message or "own code" in error_message:
            detail = "No puedes usar tu propio código QR"
        elif "formato" in error_message or "format" in error_message or "invalid" in error_message:
            detail = UserFriendlyError.INVALID_QR_FORMAT
        else:
            detail = UserFriendlyError.QR_NOT_FOUND
        
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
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
        
        # Obtener saldo actualizado de la billetera para incluir en el SMS
        wallet = PointsService.get_wallet(db, current_user.id)
        current_balance = float(wallet.balance)
        amount_value = float(transaction_data.amount) if hasattr(transaction_data.amount, '__float__') else transaction_data.amount
        
        # Enviar notificación SMS (opcional, no bloquea si falla)
        try:
            from app.services.sms_service import sms_service
            await sms_service.send_points_notification(
                phone=current_user.phone,
                amount=amount_value,
                action="Puntos redimidos",
                current_balance=current_balance,
                description=transaction_data.description
            )
            logger.info(f"✅ SMS de notificación enviado a {current_user.phone}")
        except Exception as sms_error:
            logger.warning(f"⚠️  Error enviando SMS (no crítico): {sms_error}")
        
        logger.info(f"Puntos redimidos por usuario {current_user.id}: {transaction_data.amount}")
        return transaction
        
    except Exception as e:
        logger.error(f"Error redimiendo puntos: {e}")
        error_message = str(e).lower()
        if "insufficient" in error_message or "suficiente" in error_message:
            detail = UserFriendlyError.INSUFFICIENT_POINTS
        else:
            detail = UserFriendlyError.POINTS_ERROR
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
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
            detail=UserFriendlyError.GENERIC_ERROR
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
            detail=UserFriendlyError.QR_NOT_FOUND
        )


@router.get("/qr-codes/{qr_id}/image")
async def get_qr_code_image(
    qr_id: str,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener imagen del código QR como base64 (solo administradores)"""
    from fastapi.responses import JSONResponse
    
    try:
        qr_code = QRCodeService.get_qr_code_by_id(db, qr_id)
        qr_image = QRCodeService.create_qr_image(qr_code.code)
        
        return JSONResponse(content={
            "code": qr_code.code,
            "image": qr_image,
            "value": float(qr_code.value),
            "status": qr_code.status.value
        })
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UserFriendlyError.QR_NOT_FOUND
        )


@router.get("/qr-codes/{qr_id}/stats", response_model=QRCodeStatsResponse)
async def get_qr_code_stats(
    qr_id: str,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener estadísticas detalladas de un código QR (solo administradores)"""
    try:
        stats = QRCodeService.get_qr_code_stats(db, qr_id)
        return stats
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UserFriendlyError.QR_NOT_FOUND
        )


@router.delete("/qr-codes/{qr_id}")
async def delete_qr_code(
    qr_id: str,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Eliminar o desactivar código QR (solo administradores)"""
    from app.models import QRCodeStatus
    
    try:
        qr_code = QRCodeService.get_qr_code_by_id(db, qr_id)
        
        # Si el QR ya fue usado, no se puede eliminar, solo marcar como expirado
        if qr_code.status == QRCodeStatus.USED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No se puede eliminar un código QR que ya fue usado"
            )
        
        # Cambiar estado a expirado en lugar de eliminar físicamente
        qr_code.status = QRCodeStatus.EXPIRED
        # Guardar fecha de desactivación si el campo existe
        if hasattr(qr_code, 'deactivated_at'):
            from datetime import datetime, timezone
            qr_code.deactivated_at = datetime.now(timezone.utc)
        db.commit()
        
        logger.info(f"Código QR desactivado por admin {admin_user.id}: {qr_code.code}")
        return {"message": "Código QR desactivado correctamente"}
        
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UserFriendlyError.QR_NOT_FOUND
        )



