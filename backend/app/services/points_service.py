from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import uuid
import qrcode
import io
import base64
from app.core.exceptions import NotFoundError, QRCodeError, PointsError, ConflictError
from app.models import User, Wallet, Transaction, QRCode, QRCodeUsage, TransactionType, QRCodeStatus
from app.schemas import QRCodeCreate, QRCodeScan, TransactionCreate
import logging

logger = logging.getLogger(__name__)


class QRCodeService:
    """Servicio para manejo de códigos QR"""
    
    @staticmethod
    def generate_qr_code_data() -> str:
        """Generar datos únicos para código QR"""
        return f"BH_{uuid.uuid4().hex[:16].upper()}"
    
    @staticmethod
    def create_qr_image(data: str) -> str:
        """Crear imagen QR en base64"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convertir a base64
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return f"data:image/png;base64,{img_str}"
    
    @staticmethod
    def create_qr_code(db: Session, qr_data: QRCodeCreate, issued_by: uuid.UUID) -> QRCode:
        """Crear nuevo código QR"""
        code_data = QRCodeService.generate_qr_code_data()
        
        # Verificar que el código sea único
        existing = db.query(QRCode).filter(QRCode.code == code_data).first()
        if existing:
            raise ConflictError("Error generando código QR único")
        
        # Calcular fecha de expiración si se proporciona expires_in_hours
        expires_at = qr_data.expires_at
        if qr_data.expires_in_hours and not expires_at:
            expires_at = datetime.now(timezone.utc) + timedelta(hours=qr_data.expires_in_hours)
        
        qr_code = QRCode(
            code=code_data,
            value=qr_data.value,
            description=qr_data.description,
            issued_by=issued_by,
            expires_at=expires_at,
            max_uses=qr_data.max_uses,  # None = ilimitado, número = límite
            use_count=0
        )
        
        db.add(qr_code)
        db.commit()
        db.refresh(qr_code)
        
        logger.info(f"Código QR creado: {qr_code.code} (max_uses: {qr_code.max_uses})")
        return qr_code
    
    @staticmethod
    def scan_qr_code(db: Session, scan_data: QRCodeScan, user_id: uuid.UUID) -> Transaction:
        """Escanear código QR y acreditar puntos (soporta QR reutilizables)"""
        # Verificar que el usuario esté activo
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundError("Usuario no encontrado")
        if not user.is_active:
            raise QRCodeError("No puedes acumular puntos. Tu cuenta está inactiva. Contacta al administrador.")
        
        # Buscar código QR
        qr_code = db.query(QRCode).filter(QRCode.code == scan_data.code).first()
        if not qr_code:
            raise NotFoundError("Código QR no encontrado")
        
        # Verificar estado
        if qr_code.status != QRCodeStatus.ACTIVE:
            raise QRCodeError("El código QR ya fue utilizado o expiró")
        
        # Verificar expiración
        if qr_code.expires_at and qr_code.expires_at < datetime.now(timezone.utc):
            qr_code.status = QRCodeStatus.EXPIRED
            # Guardar fecha de desactivación si el campo existe
            if hasattr(qr_code, 'deactivated_at'):
                qr_code.deactivated_at = datetime.now(timezone.utc)
            db.commit()
            raise QRCodeError("El código QR ha expirado")
        
        # Verificar que no sea del mismo usuario que lo emitió
        if qr_code.issued_by == user_id:
            raise QRCodeError("No puedes usar tu propio código QR")
        
        # Verificar si el usuario ya usó este QR (evitar duplicados)
        existing_usage = db.query(QRCodeUsage).filter(
            and_(
                QRCodeUsage.qr_code_id == qr_code.id,
                QRCodeUsage.used_by_user == user_id
            )
        ).first()
        
        if existing_usage:
            raise QRCodeError("Ya has usado este código QR anteriormente")
        
        # Verificar límite de usos (si max_uses está definido)
        if qr_code.max_uses is not None and qr_code.use_count >= qr_code.max_uses:
            qr_code.status = QRCodeStatus.USED
            db.commit()
            raise QRCodeError(f"Este código QR ha alcanzado su límite de usos ({qr_code.max_uses})")
        
        # Obtener o crear billetera del usuario
        wallet = db.query(Wallet).filter(Wallet.user_id == user_id).first()
        if not wallet:
            # Crear billetera si no existe
            wallet = Wallet(user_id=user_id)
            db.add(wallet)
            db.flush()  # Flush para obtener el ID sin hacer commit todavía
        
        # Crear transacción
        transaction = Transaction(
            wallet_id=wallet.id,
            user_id=user_id,
            type=TransactionType.QR_SCAN,
            amount=qr_code.value,
            description=f"Puntos por escanear QR: {qr_code.description or qr_code.code}",
            metadata=f'{{"qr_code_id": "{qr_code.id}", "qr_code": "{qr_code.code}"}}'
        )
        db.add(transaction)
        db.flush()  # Flush para obtener el ID de la transacción
        
        # Registrar el uso del QR
        qr_usage = QRCodeUsage(
            qr_code_id=qr_code.id,
            used_by_user=user_id,
            transaction_id=transaction.id
        )
        db.add(qr_usage)
        
        # Actualizar contador de usos y campos de compatibilidad
        qr_code.use_count += 1
        qr_code.used_by_user = user_id  # Mantener último usuario para compatibilidad
        qr_code.used_at = datetime.now(timezone.utc)  # Mantener último uso para compatibilidad
        
        # Si se alcanzó el límite de usos, marcar como USED
        if qr_code.max_uses is not None and qr_code.use_count >= qr_code.max_uses:
            qr_code.status = QRCodeStatus.USED
            # Guardar fecha de desactivación si el campo existe
            if hasattr(qr_code, 'deactivated_at'):
                qr_code.deactivated_at = datetime.now(timezone.utc)
            logger.info(f"Código QR {qr_code.code} alcanzó su límite de usos ({qr_code.max_uses})")
        
        # Actualizar billetera
        wallet.balance += qr_code.value
        wallet.total_earned += qr_code.value
        
        db.commit()
        db.refresh(transaction)
        
        logger.info(f"Código QR escaneado: {qr_code.code} por usuario {user_id} (uso {qr_code.use_count}/{qr_code.max_uses if qr_code.max_uses else '∞'})")
        return transaction
    
    @staticmethod
    def get_user_qr_codes(db: Session, user_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[QRCode]:
        """Obtener códigos QR emitidos por un usuario"""
        return db.query(QRCode).filter(
            QRCode.issued_by == user_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_qr_code_by_id(db: Session, qr_id: uuid.UUID) -> QRCode:
        """Obtener código QR por ID"""
        qr_code = db.query(QRCode).filter(QRCode.id == qr_id).first()
        if not qr_code:
            raise NotFoundError("Código QR no encontrado")
        return qr_code
    
    @staticmethod
    def get_qr_code_stats(db: Session, qr_id: uuid.UUID) -> dict:
        """Obtener estadísticas detalladas de un código QR"""
        qr_code = QRCodeService.get_qr_code_by_id(db, qr_id)
        
        # Obtener todos los usos del QR con información del usuario
        usages = db.query(QRCodeUsage).filter(
            QRCodeUsage.qr_code_id == qr_id
        ).order_by(QRCodeUsage.used_at.desc()).all()
        
        # Calcular puntos totales otorgados
        total_points_granted = qr_code.value * qr_code.use_count
        
        # Preparar información de usos
        usage_info = []
        for usage in usages:
            user = db.query(User).filter(User.id == usage.used_by_user).first()
            if user:
                usage_info.append({
                    "id": usage.id,
                    "user_id": usage.used_by_user,
                    "user_name": f"{user.first_name} {user.last_name}",
                    "user_email": user.email,
                    "used_at": usage.used_at,
                    "transaction_id": usage.transaction_id
                })
        
        return {
            "qr_code_id": qr_code.id,
            "code": qr_code.code,
            "value": qr_code.value,
            "description": qr_code.description,
            "status": qr_code.status,
            "max_uses": qr_code.max_uses,
            "use_count": qr_code.use_count,
            "total_points_granted": total_points_granted,
            "created_at": qr_code.created_at,
            "expires_at": qr_code.expires_at,
            "usages": usage_info
        }


class PointsService:
    """Servicio para manejo de puntos"""
    
    @staticmethod
    def get_wallet(db: Session, user_id: uuid.UUID) -> Wallet:
        """Obtener billetera del usuario"""
        wallet = db.query(Wallet).filter(Wallet.user_id == user_id).first()
        if not wallet:
            # Crear billetera si no existe
            wallet = Wallet(user_id=user_id)
            db.add(wallet)
            db.commit()
            db.refresh(wallet)
        return wallet
    
    @staticmethod
    def add_points(db: Session, user_id: uuid.UUID, amount: Decimal, description: str, metadata: dict = None) -> Transaction:
        """Añadir puntos a la billetera"""
        # Verificar que el usuario esté activo
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundError("Usuario no encontrado")
        if not user.is_active:
            raise PointsError("No se pueden añadir puntos. El usuario está inactivo.")
        
        wallet = PointsService.get_wallet(db, user_id)
        
        transaction = Transaction(
            wallet_id=wallet.id,
            user_id=user_id,
            type=TransactionType.BONUS,
            amount=amount,
            description=description,
            metadata=str(metadata) if metadata else None
        )
        
        wallet.balance += amount
        wallet.total_earned += amount
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        logger.info(f"Puntos añadidos: {amount} al usuario {user_id}")
        return transaction
    
    @staticmethod
    def redeem_points(db: Session, user_id: uuid.UUID, amount: Decimal, description: str, metadata: dict = None) -> Transaction:
        """Redimir puntos de la billetera"""
        # Verificar que el usuario esté activo
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundError("Usuario no encontrado")
        if not user.is_active:
            raise PointsError("No puedes redimir puntos. Tu cuenta está inactiva. Contacta al administrador.")
        
        wallet = PointsService.get_wallet(db, user_id)
        
        if wallet.balance < amount:
            raise PointsError("Saldo insuficiente de puntos")
        
        transaction = Transaction(
            wallet_id=wallet.id,
            user_id=user_id,
            type=TransactionType.REDEMPTION,
            amount=-amount,  # Negativo para redención
            description=description,
            metadata=str(metadata) if metadata else None
        )
        
        wallet.balance -= amount
        wallet.total_redeemed += amount
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        logger.info(f"Puntos redimidos: {amount} del usuario {user_id}")
        return transaction
    
    @staticmethod
    def get_transactions(db: Session, user_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[Transaction]:
        """Obtener transacciones del usuario"""
        return db.query(Transaction).filter(
            Transaction.user_id == user_id
        ).order_by(Transaction.created_at.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_transaction_stats(db: Session, user_id: uuid.UUID) -> dict:
        """Obtener estadísticas de transacciones del usuario"""
        wallet = PointsService.get_wallet(db, user_id)
        
        # Transacciones del último mes
        last_month = datetime.now(timezone.utc) - timedelta(days=30)
        recent_transactions = db.query(Transaction).filter(
            and_(
                Transaction.user_id == user_id,
                Transaction.created_at >= last_month
            )
        ).all()
        
        return {
            "current_balance": wallet.balance,
            "total_earned": wallet.total_earned,
            "total_redeemed": wallet.total_redeemed,
            "recent_transactions_count": len(recent_transactions),
            "last_transaction": recent_transactions[0].created_at if recent_transactions else None
        }



