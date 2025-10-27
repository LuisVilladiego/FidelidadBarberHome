from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from app.models import UserRole, TransactionType, QRCodeStatus, OrderStatus, PQRSType, PQRStatus
import uuid


# Schemas base
class BaseSchema(BaseModel):
    """Schema base con configuración común"""
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            Decimal: lambda v: float(v),
            uuid.UUID: lambda v: str(v)
        }


# Schemas de Usuario
class UserBase(BaseSchema):
    email: EmailStr
    phone: str
    first_name: str
    last_name: str


class UserCreate(UserBase):
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('La contraseña debe tener al menos 8 caracteres')
        return v


class UserUpdate(BaseSchema):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None


class UserResponse(UserBase):
    id: uuid.UUID
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime] = None


class UserLogin(BaseSchema):
    email: EmailStr
    password: str


# Schemas de Autenticación
class Token(BaseSchema):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseSchema):
    user_id: Optional[uuid.UUID] = None


class OTPRequest(BaseSchema):
    phone: str


class OTPVerify(BaseSchema):
    phone: str
    code: str


# Schemas de Billetera
class WalletResponse(BaseSchema):
    id: uuid.UUID
    user_id: uuid.UUID
    balance: Decimal
    total_earned: Decimal
    total_redeemed: Decimal
    created_at: datetime


# Schemas de Transacción
class TransactionResponse(BaseSchema):
    id: uuid.UUID
    wallet_id: uuid.UUID
    user_id: uuid.UUID
    type: TransactionType
    amount: Decimal
    description: Optional[str] = None
    metadata: Optional[str] = None
    created_at: datetime


class TransactionCreate(BaseSchema):
    type: TransactionType
    amount: Decimal
    description: Optional[str] = None
    metadata: Optional[dict] = None


# Schemas de Código QR
class QRCodeBase(BaseSchema):
    value: Decimal
    description: Optional[str] = None


class QRCodeCreate(QRCodeBase):
    expires_at: Optional[datetime] = None


class QRCodeResponse(QRCodeBase):
    id: uuid.UUID
    code: str
    status: QRCodeStatus
    issued_by: uuid.UUID
    used_by_user: Optional[uuid.UUID] = None
    used_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    created_at: datetime


class QRCodeScan(BaseSchema):
    code: str


# Schemas de Producto
class ProductBase(BaseSchema):
    title: str
    description: Optional[str] = None
    price: Decimal
    price_points: Decimal
    stock: int
    category: Optional[str] = None


class ProductCreate(ProductBase):
    images: Optional[List[str]] = None


class ProductUpdate(BaseSchema):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    price_points: Optional[Decimal] = None
    stock: Optional[int] = None
    images: Optional[List[str]] = None
    category: Optional[str] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    id: uuid.UUID
    images: Optional[List[str]] = None
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None


# Schemas de Pedido
class OrderItemCreate(BaseSchema):
    product_id: uuid.UUID
    quantity: int


class OrderCreate(BaseSchema):
    items: List[OrderItemCreate]
    shipping_address: Optional[str] = None
    notes: Optional[str] = None


class OrderItemResponse(BaseSchema):
    id: uuid.UUID
    product_id: uuid.UUID
    quantity: int
    unit_price: Decimal
    unit_points: Decimal
    total_price: Decimal
    total_points: Decimal
    product: ProductResponse


class OrderResponse(BaseSchema):
    id: uuid.UUID
    user_id: uuid.UUID
    total_price: Decimal
    total_points: Decimal
    status: OrderStatus
    shipping_address: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    items: List[OrderItemResponse]


# Schemas de PQRS
class PQRBase(BaseSchema):
    type: PQRSType
    title: str
    message: str


class PQRCreate(PQRBase):
    pass


class PQRUpdate(BaseSchema):
    status: Optional[PQRStatus] = None
    response: Optional[str] = None


class PQRResponse(PQRBase):
    id: uuid.UUID
    user_id: uuid.UUID
    status: PQRStatus
    response: Optional[str] = None
    responded_by: Optional[uuid.UUID] = None
    responded_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


# Schemas de respuesta paginada
class PaginatedResponse(BaseSchema):
    items: List[dict]
    total: int
    page: int
    size: int
    pages: int


# Schemas de estadísticas
class StatsResponse(BaseSchema):
    total_users: int
    total_products: int
    total_orders: int
    total_qr_codes: int
    total_points_earned: Decimal
    total_points_redeemed: Decimal
    active_pqrs: int



