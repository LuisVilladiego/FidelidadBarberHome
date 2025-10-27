from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime, timedelta
from decimal import Decimal
import uuid
import qrcode
import io
import base64
from app.core.exceptions import NotFoundError, QRCodeError, PointsError, ConflictError
from app.models import User, Wallet, Transaction, QRCode, TransactionType, QRCodeStatus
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
        
        qr_code = QRCode(
            code=code_data,
            value=qr_data.value,
            description=qr_data.description,
            issued_by=issued_by,
            expires_at=qr_data.expires_at
        )
        
        db.add(qr_code)
        db.commit()
        db.refresh(qr_code)
        
        logger.info(f"Código QR creado: {qr_code.code}")
        return qr_code
    
    @staticmethod
    def scan_qr_code(db: Session, scan_data: QRCodeScan, user_id: uuid.UUID) -> Transaction:
        """Escanear código QR y acreditar puntos"""
        # Buscar código QR
        qr_code = db.query(QRCode).filter(QRCode.code == scan_data.code).first()
        if not qr_code:
            raise NotFoundError("Código QR no encontrado")
        
        # Verificar estado
        if qr_code.status != QRCodeStatus.ACTIVE:
            raise QRCodeError("El código QR ya fue utilizado o expiró")
        
        # Verificar expiración
        if qr_code.expires_at and qr_code.expires_at < datetime.utcnow():
            qr_code.status = QRCodeStatus.EXPIRED
            db.commit()
            raise QRCodeError("El código QR ha expirado")
        
        # Verificar que no sea del mismo usuario que lo emitió
        if qr_code.issued_by == user_id:
            raise QRCodeError("No puedes usar tu propio código QR")
        
        # Obtener billetera del usuario
        wallet = db.query(Wallet).filter(Wallet.user_id == user_id).first()
        if not wallet:
            raise NotFoundError("Billetera no encontrada")
        
        # Marcar código como usado
        qr_code.status = QRCodeStatus.USED
        qr_code.used_by_user = user_id
        qr_code.used_at = datetime.utcnow()
        
        # Crear transacción
        transaction = Transaction(
            wallet_id=wallet.id,
            user_id=user_id,
            type=TransactionType.QR_SCAN,
            amount=qr_code.value,
            description=f"Puntos por escanear QR: {qr_code.description or qr_code.code}",
            metadata=f'{{"qr_code_id": "{qr_code.id}", "qr_code": "{qr_code.code}"}}'
        )
        
        # Actualizar billetera
        wallet.balance += qr_code.value
        wallet.total_earned += qr_code.value
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        logger.info(f"Código QR escaneado: {qr_code.code} por usuario {user_id}")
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
        last_month = datetime.utcnow() - timedelta(days=30)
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



