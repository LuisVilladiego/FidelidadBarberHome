from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import logging
import base64
import os
from pathlib import Path

from app.core.database import get_db
from app.core.config import settings
from app.core.exceptions import NotFoundError
from app.schemas import UserResponse, UserUpdate
from app.models import (
    User, UserRole, Wallet, Transaction, Order, OrderItem, 
    PQR, QRCode, QRCodeUsage
)
from app.api.v1.endpoints.auth import get_current_active_user, get_admin_user
from app.utils.error_messages import UserFriendlyError
from app.utils.file_validator import validate_uploaded_file

logger = logging.getLogger(__name__)

router = APIRouter()

# Directorio para almacenar fotos de perfil
UPLOAD_DIR = Path("uploads/profile_pictures")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """Obtener información del usuario actual"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Actualizar información del usuario actual"""
    # Verificar si el teléfono ya está en uso por otro usuario
    if user_update.phone and user_update.phone != current_user.phone:
        existing_phone = db.query(User).filter(
            User.phone == user_update.phone,
            User.id != current_user.id
        ).first()
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=UserFriendlyError.PHONE_ALREADY_EXISTS
            )
    
    # Actualizar campos
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    
    logger.info(f"Usuario actualizado: {current_user.email}")
    return current_user


@router.post("/me/profile-picture", response_model=UserResponse)
async def upload_profile_picture(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Subir o actualizar foto de perfil del usuario actual"""
    try:
        # Validar archivo de forma segura (tipo, tamaño, firma)
        file_content = await validate_uploaded_file(
            file,
            max_size=settings.MAX_FILE_SIZE,
            allowed_types=settings.ALLOWED_FILE_TYPES
        )
        
        # Convertir a base64 para almacenar en la base de datos
        # En producción, sería mejor guardar el archivo en un servicio de almacenamiento (S3, etc.)
        try:
            image_base64 = base64.b64encode(file_content).decode('utf-8')
            data_url = f"data:{file.content_type};base64,{image_base64}"
        except Exception as e:
            logger.error(f"Error codificando imagen a base64: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error procesando la imagen"
            )
        
        # Actualizar foto de perfil del usuario
        try:
            current_user.profile_picture = data_url
            db.commit()
            db.refresh(current_user)
            
            logger.info(f"Foto de perfil actualizada para usuario: {current_user.email}")
            return current_user
        except Exception as e:
            logger.error(f"Error guardando foto de perfil en base de datos: {e}", exc_info=True)
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error guardando la foto de perfil"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error inesperado subiendo foto de perfil: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error subiendo foto de perfil"
        )


@router.delete("/me/profile-picture", response_model=UserResponse)
async def delete_profile_picture(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Eliminar foto de perfil del usuario actual"""
    current_user.profile_picture = None
    db.commit()
    db.refresh(current_user)
    
    logger.info(f"Foto de perfil eliminada para usuario: {current_user.email}")
    return current_user


# Endpoints para administradores
@router.get("/", response_model=List[UserResponse])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener lista de usuarios (solo administradores)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener usuario por ID (solo administradores)"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UserFriendlyError.NOT_FOUND
        )
    return user


@router.put("/{user_id}/activate")
async def activate_user(
    user_id: str,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Activar usuario (solo administradores)"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UserFriendlyError.NOT_FOUND
        )
    
    user.is_active = True
    db.commit()
    
    logger.info(f"Usuario activado por admin {admin_user.id}: {user.email}")
    return {"message": "Usuario activado correctamente"}


@router.put("/{user_id}/deactivate")
async def deactivate_user(
    user_id: str,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Desactivar usuario (solo administradores)"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UserFriendlyError.NOT_FOUND
        )
    
    user.is_active = False
    db.commit()
    
    logger.info(f"Usuario desactivado por admin {admin_user.id}: {user.email}")
    return {"message": "Usuario desactivado correctamente"}


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Eliminar usuario definitivamente (solo administradores)"""
    # No permitir que un admin se elimine a sí mismo
    if str(admin_user.id) == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No puedes eliminar tu propia cuenta"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UserFriendlyError.NOT_FOUND
        )
    
    # Guardar información para el log antes de eliminar
    user_email = user.email
    user_id_uuid = user.id
    
    try:
        # Eliminar registros relacionados en el orden correcto
        
        # 1. Eliminar QRCodeUsage relacionado con este usuario
        qr_code_usages = db.query(QRCodeUsage).filter(QRCodeUsage.used_by_user == user_id_uuid).all()
        for usage in qr_code_usages:
            db.delete(usage)
        logger.info(f"Eliminados {len(qr_code_usages)} registros de QRCodeUsage")
        
        # 2. Eliminar Transactions del usuario
        transactions = db.query(Transaction).filter(Transaction.user_id == user_id_uuid).all()
        for transaction in transactions:
            db.delete(transaction)
        logger.info(f"Eliminadas {len(transactions)} transacciones")
        
        # 3. Eliminar OrderItems de las órdenes del usuario
        orders = db.query(Order).filter(Order.user_id == user_id_uuid).all()
        order_ids = [order.id for order in orders]
        if order_ids:
            order_items = db.query(OrderItem).filter(OrderItem.order_id.in_(order_ids)).all()
            for item in order_items:
                db.delete(item)
            logger.info(f"Eliminados {len(order_items)} items de pedidos")
        
        # 4. Eliminar Orders del usuario
        for order in orders:
            db.delete(order)
        logger.info(f"Eliminadas {len(orders)} órdenes")
        
        # 5. Eliminar PQRS donde el usuario es el creador
        # Nota: No eliminamos PQRS donde el usuario es responded_by, solo actualizamos
        pqrs = db.query(PQR).filter(PQR.user_id == user_id_uuid).all()
        for pqr in pqrs:
            db.delete(pqr)
        logger.info(f"Eliminados {len(pqrs)} PQRS")
        
        # Actualizar PQRS donde el usuario respondió (poner responded_by a NULL)
        pqrs_responded = db.query(PQR).filter(PQR.responded_by == user_id_uuid).all()
        for pqr in pqrs_responded:
            pqr.responded_by = None
            pqr.responded_at = None
        logger.info(f"Actualizados {len(pqrs_responded)} PQRS donde el usuario respondió")
        
        # 6. Manejar QRCode: 
        # - Si el usuario creó códigos QR (issued_by), transferirlos al admin que elimina
        # - Actualizar used_by_user a NULL si el usuario usó el código
        qr_codes_issued = db.query(QRCode).filter(QRCode.issued_by == user_id_uuid).all()
        for qr_code in qr_codes_issued:
            qr_code.issued_by = admin_user.id
        logger.info(f"Transferidos {len(qr_codes_issued)} códigos QR creados por el usuario al admin")
        
        qr_codes_used = db.query(QRCode).filter(QRCode.used_by_user == user_id_uuid).all()
        for qr_code in qr_codes_used:
            qr_code.used_by_user = None
            qr_code.used_at = None
        logger.info(f"Actualizados {len(qr_codes_used)} códigos QR usados por el usuario")
        
        # 7. Eliminar Wallet del usuario
        wallet = db.query(Wallet).filter(Wallet.user_id == user_id_uuid).first()
        if wallet:
            db.delete(wallet)
            logger.info("Billetera eliminada")
        
        # 8. Finalmente, eliminar el usuario
        db.delete(user)
        db.commit()
        
        logger.info(f"Usuario eliminado definitivamente por admin {admin_user.id}: {user_email} (ID: {user_id_uuid})")
        return {"message": "Usuario eliminado definitivamente"}
    except Exception as e:
        db.rollback()
        logger.error(f"Error eliminando usuario {user_email}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al eliminar el usuario: {str(e)}"
        )



