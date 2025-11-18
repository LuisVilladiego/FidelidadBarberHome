from sqlalchemy import Column, String, Integer, DateTime, Boolean, Text, ForeignKey, Numeric, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from app.core.database import Base


class UserRole(str, enum.Enum):
    """Roles de usuario"""
    CLIENT = "client"
    ADMIN = "admin"
    BARBER = "barber"


class TransactionType(str, enum.Enum):
    """Tipos de transacción"""
    QR_SCAN = "qr_scan"
    REDEMPTION = "redemption"
    PURCHASE = "purchase"
    REFUND = "refund"
    BONUS = "bonus"


class QRCodeStatus(str, enum.Enum):
    """Estados de código QR"""
    ACTIVE = "active"
    USED = "used"
    EXPIRED = "expired"


class OrderStatus(str, enum.Enum):
    """Estados de pedido"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PQRSType(str, enum.Enum):
    """Tipos de PQRS"""
    PETITION = "petition"
    COMPLAINT = "complaint"
    CLAIM = "claim"
    SUGGESTION = "suggestion"


class PQRStatus(str, enum.Enum):
    """Estados de PQRS"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class User(Base):
    """Modelo de usuario"""
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.CLIENT, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)  # Verificación por teléfono
    email_verified = Column(Boolean, default=False, nullable=False)  # Verificación por email
    profile_picture = Column(Text, nullable=True)  # Foto de perfil en base64 (data URL)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))

    # Relaciones
    wallet = relationship("Wallet", back_populates="user", uselist=False)
    transactions = relationship("Transaction", back_populates="user")
    qr_codes_used = relationship("QRCode", back_populates="used_by_user_rel", primaryjoin="User.id == QRCode.used_by_user")
    orders = relationship("Order", back_populates="user")
    pqrs = relationship("PQR", back_populates="user", primaryjoin="User.id == PQR.user_id")


class Wallet(Base):
    """Modelo de billetera de puntos"""
    __tablename__ = "wallets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False)
    balance = Column(Numeric(10, 2), default=0, nullable=False)
    total_earned = Column(Numeric(10, 2), default=0, nullable=False)
    total_redeemed = Column(Numeric(10, 2), default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    user = relationship("User", back_populates="wallet")
    transactions = relationship("Transaction", back_populates="wallet")


class Transaction(Base):
    """Modelo de transacción"""
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    type = Column(SQLEnum(TransactionType), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    description = Column(Text, nullable=True)
    metadata_json = Column(Text, nullable=True)  # JSON string
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    wallet = relationship("Wallet", back_populates="transactions")
    user = relationship("User", back_populates="transactions")


class QRCode(Base):
    """Modelo de código QR"""
    __tablename__ = "qr_codes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(255), unique=True, nullable=False, index=True)
    value = Column(Numeric(10, 2), nullable=False)  # Puntos que otorga
    description = Column(String(255), nullable=True)
    status = Column(SQLEnum(QRCodeStatus), default=QRCodeStatus.ACTIVE, nullable=False)
    issued_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    used_by_user = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)  # Mantener para compatibilidad (último usuario)
    used_at = Column(DateTime(timezone=True), nullable=True)  # Mantener para compatibilidad (último uso)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    max_uses = Column(Integer, nullable=True)  # None = ilimitado, número = límite de usos
    use_count = Column(Integer, default=0, nullable=False)  # Contador de usos
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # Relaciones
    issued_by_user_rel = relationship("User", foreign_keys=[issued_by])
    used_by_user_rel = relationship("User", foreign_keys=[used_by_user], back_populates="qr_codes_used")
    usages = relationship("QRCodeUsage", back_populates="qr_code", cascade="all, delete-orphan")


class Product(Base):
    """Modelo de producto"""
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)  # Precio en dinero
    price_points = Column(Numeric(10, 2), nullable=False)  # Precio en puntos
    stock = Column(Integer, default=0, nullable=False)
    images = Column(Text, nullable=True)  # JSON array de URLs
    category = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    order_items = relationship("OrderItem", back_populates="product")


class Order(Base):
    """Modelo de pedido"""
    __tablename__ = "orders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    total_price = Column(Numeric(10, 2), default=0, nullable=False)
    total_points = Column(Numeric(10, 2), default=0, nullable=False)
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.PENDING, nullable=False)
    shipping_address = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")


class OrderItem(Base):
    """Modelo de item de pedido"""
    __tablename__ = "order_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    unit_points = Column(Numeric(10, 2), nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False)
    total_points = Column(Numeric(10, 2), nullable=False)

    # Relaciones
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")


class PQR(Base):
    """Modelo de PQRS"""
    __tablename__ = "pqrs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    type = Column(SQLEnum(PQRSType), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(SQLEnum(PQRStatus), default=PQRStatus.OPEN, nullable=False)
    response = Column(Text, nullable=True)
    responded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    responded_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relaciones
    user = relationship("User", back_populates="pqrs", foreign_keys=[user_id])
    responder = relationship("User", foreign_keys=[responded_by])


class QRCodeUsage(Base):
    """Modelo para rastrear cada uso de un código QR"""
    __tablename__ = "qr_code_usages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    qr_code_id = Column(UUID(as_uuid=True), ForeignKey("qr_codes.id"), nullable=False, index=True)
    used_by_user = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    used_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    transaction_id = Column(UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=True)
    
    # Relaciones
    qr_code = relationship("QRCode", back_populates="usages")
    user = relationship("User", foreign_keys=[used_by_user])
    transaction = relationship("Transaction", foreign_keys=[transaction_id])


class OTPCode(Base):
    """Modelo de código OTP"""
    __tablename__ = "otp_codes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phone = Column(String(20), nullable=True, index=True)  # Nullable para permitir códigos por email
    email = Column(String(255), nullable=True, index=True)  # Nullable para permitir códigos por teléfono
    code = Column(String(6), nullable=False)
    otp_type = Column(String(20), default='phone', nullable=False)  # 'phone' o 'email'
    is_used = Column(Boolean, default=False, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())



