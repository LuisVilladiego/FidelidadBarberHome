from pydantic import BaseModel, EmailStr, validator, model_validator, field_validator
from typing import Optional, List, Union
from datetime import datetime
from decimal import Decimal
from app.models import UserRole, TransactionType, QRCodeStatus, OrderStatus, PQRSType, PQRStatus
from app.utils.password_validator import validate_password_for_user, PasswordValidationError
import uuid
import json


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
    
    @model_validator(mode='after')
    def validate_and_normalize(self):
        """Validar y normalizar datos del usuario"""
        # Validar y normalizar teléfono
        from app.utils.phone_validator import PhoneValidator, PhoneValidationError
        try:
            is_valid, normalized_phone, error_msg = PhoneValidator.validate_phone(self.phone)
            if not is_valid:
                raise ValueError(error_msg if error_msg else "El número de teléfono no es válido. Por favor verifica que hayas ingresado el número correctamente.")
            # Actualizar el teléfono con el formato normalizado
            self.phone = normalized_phone
        except PhoneValidationError as e:
            raise ValueError(e.message)
        except Exception as e:
            raise ValueError(f"Error al validar el teléfono: {str(e)}. Por favor verifica que hayas ingresado el número correctamente.")
        
        # Validar contraseña según criterios de seguridad de Google
        if not self.password:
            return self
        
        try:
            # Validar contraseña con todos los criterios usando información del usuario
            validate_password_for_user(
                password=self.password,
                first_name=self.first_name,
                last_name=self.last_name,
                email=self.email,
                phone=self.phone
            )
        except PasswordValidationError as e:
            # Combinar todos los errores en un mensaje legible
            error_message = "; ".join(e.errors) if e.errors else e.message
            raise ValueError(error_message)
        return self


class UserUpdate(BaseSchema):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    
    @model_validator(mode='after')
    def validate_phone_if_provided(self):
        """Validar teléfono si se proporciona en la actualización"""
        if self.phone is not None:
            from app.utils.phone_validator import PhoneValidator, PhoneValidationError
            try:
                is_valid, normalized_phone, error_msg = PhoneValidator.validate_phone(self.phone)
                if not is_valid:
                    raise ValueError(f"Teléfono inválido: {error_msg}")
                # Actualizar el teléfono con el formato normalizado
                self.phone = normalized_phone
            except PhoneValidationError as e:
                raise ValueError(f"Teléfono inválido: {e.message}")
        return self


class PasswordChange(BaseSchema):
    current_password: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        """Validar nueva contraseña según criterios de seguridad de Google"""
        try:
            # Validar la nueva contraseña (sin información personal ya que no la tenemos aquí)
            validate_password_for_user(password=v)
        except PasswordValidationError as e:
            # Combinar todos los errores en un mensaje legible
            error_message = "; ".join(e.errors) if e.errors else e.message
            raise ValueError(error_message)
        return v


class UserResponse(UserBase):
    id: uuid.UUID
    role: UserRole
    is_active: bool
    is_verified: bool  # Verificación por teléfono
    email_verified: bool  # Verificación por email
    profile_picture: Optional[str] = None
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
    
    @model_validator(mode='after')
    def validate_phone(self):
        """Validar y normalizar teléfono"""
        from app.utils.phone_validator import PhoneValidator, PhoneValidationError
        try:
            is_valid, normalized_phone, error_msg = PhoneValidator.validate_phone(self.phone)
            if not is_valid:
                raise ValueError(f"Teléfono inválido: {error_msg}")
            self.phone = normalized_phone
        except PhoneValidationError as e:
            raise ValueError(f"Teléfono inválido: {e.message}")
        return self


class OTPVerify(BaseSchema):
    phone: str
    code: str
    
    @model_validator(mode='after')
    def validate_phone(self):
        """Validar y normalizar teléfono"""
        from app.utils.phone_validator import PhoneValidator, PhoneValidationError
        try:
            is_valid, normalized_phone, error_msg = PhoneValidator.validate_phone(self.phone)
            if not is_valid:
                raise ValueError(f"Teléfono inválido: {error_msg}")
            self.phone = normalized_phone
        except PhoneValidationError as e:
            raise ValueError(f"Teléfono inválido: {e.message}")
        return self


class EmailOTPRequest(BaseSchema):
    email: str


class EmailOTPVerify(BaseSchema):
    email: str
    code: str


class PasswordResetRequest(BaseSchema):
    email: Optional[str] = None
    phone: Optional[str] = None
    
    @model_validator(mode='after')
    def validate_input(self):
        """Validar que se proporcione email o teléfono"""
        if not self.email and not self.phone:
            raise ValueError("Debes proporcionar un email o un número de teléfono")
        if self.email and self.phone:
            raise ValueError("Proporciona solo email o teléfono, no ambos")
        
        # Validar y normalizar teléfono si se proporciona
        if self.phone:
            from app.utils.phone_validator import PhoneValidator, PhoneValidationError
            try:
                is_valid, normalized_phone, error_msg = PhoneValidator.validate_phone(self.phone)
                if not is_valid:
                    raise ValueError(f"Teléfono inválido: {error_msg}")
                self.phone = normalized_phone
            except PhoneValidationError as e:
                raise ValueError(f"Teléfono inválido: {e.message}")
        
        return self


class PasswordResetVerify(BaseSchema):
    email: Optional[str] = None
    phone: Optional[str] = None
    code: str
    
    @model_validator(mode='after')
    def validate_input(self):
        """Validar que se proporcione email o teléfono"""
        if not self.email and not self.phone:
            raise ValueError("Debes proporcionar un email o un número de teléfono")
        if self.email and self.phone:
            raise ValueError("Proporciona solo email o teléfono, no ambos")
        
        # Validar y normalizar teléfono si se proporciona
        if self.phone:
            from app.utils.phone_validator import PhoneValidator, PhoneValidationError
            try:
                is_valid, normalized_phone, error_msg = PhoneValidator.validate_phone(self.phone)
                if not is_valid:
                    raise ValueError(f"Teléfono inválido: {error_msg}")
                self.phone = normalized_phone
            except PhoneValidationError as e:
                raise ValueError(f"Teléfono inválido: {e.message}")
        
        return self


class PasswordResetConfirm(BaseSchema):
    email: Optional[str] = None
    phone: Optional[str] = None
    code: str
    new_password: str
    
    @model_validator(mode='after')
    def validate_input(self):
        """Validar que se proporcione email o teléfono"""
        if not self.email and not self.phone:
            raise ValueError("Debes proporcionar un email o un número de teléfono")
        if self.email and self.phone:
            raise ValueError("Proporciona solo email o teléfono, no ambos")
        
        # Validar y normalizar teléfono si se proporciona
        if self.phone:
            from app.utils.phone_validator import PhoneValidator, PhoneValidationError
            try:
                is_valid, normalized_phone, error_msg = PhoneValidator.validate_phone(self.phone)
                if not is_valid:
                    raise ValueError(f"Teléfono inválido: {error_msg}")
                self.phone = normalized_phone
            except PhoneValidationError as e:
                raise ValueError(f"Teléfono inválido: {e.message}")
        
        return self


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
    max_uses: Optional[int] = None  # None = ilimitado, número = límite de usos
    expires_in_hours: Optional[int] = None  # Para facilitar la creación desde el frontend


class QRCodeResponse(QRCodeBase):
    id: uuid.UUID
    code: str
    status: QRCodeStatus
    issued_by: uuid.UUID
    used_by_user: Optional[uuid.UUID] = None
    used_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    max_uses: Optional[int] = None
    use_count: int = 0
    created_at: datetime


class QRCodeScan(BaseSchema):
    code: str


class QRCodeUsageInfo(BaseSchema):
    """Información de un uso de QR"""
    id: uuid.UUID
    user_id: uuid.UUID
    user_name: str
    user_email: str
    used_at: datetime
    transaction_id: Optional[uuid.UUID] = None


class QRCodeStatsResponse(BaseSchema):
    """Estadísticas de un código QR"""
    qr_code_id: uuid.UUID
    code: str
    value: Decimal
    description: Optional[str] = None
    status: QRCodeStatus
    max_uses: Optional[int] = None
    use_count: int
    total_points_granted: Decimal
    created_at: datetime
    expires_at: Optional[datetime] = None
    usages: List[QRCodeUsageInfo] = []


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
    
    @field_validator('images', mode='before')
    @classmethod
    def parse_images(cls, v: Union[str, List[str], None]) -> Optional[List[str]]:
        """Convertir images de JSON string a lista si es necesario"""
        if v is None:
            return []
        
        # Si ya es una lista, retornarla
        if isinstance(v, list):
            return v
        
        # Si es una cadena, intentar parsearla como JSON
        if isinstance(v, str):
            # Si está vacía, retornar lista vacía
            if not v.strip():
                return []
            
            try:
                # Intentar parsear como JSON
                parsed = json.loads(v)
                # Si el resultado es una lista, retornarla
                if isinstance(parsed, list):
                    return parsed
                # Si es una cadena simple, convertirla a lista
                elif isinstance(parsed, str):
                    return [parsed]
                else:
                    return []
            except (json.JSONDecodeError, TypeError):
                # Si no es JSON válido, tratar como cadena simple y convertir a lista
                return [v] if v else []
        
        # Si es otro tipo, retornar lista vacía
        return []


# Schemas de Pedido
class OrderItemCreate(BaseSchema):
    product_id: uuid.UUID
    quantity: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "123e4567-e89b-12d3-a456-426614174000",
                "quantity": 1
            }
        }


class OrderCreate(BaseSchema):
    items: List[OrderItemCreate]
    shipping_address: Optional[str] = None
    notes: Optional[str] = None
    
    @field_validator('items', mode='before')
    @classmethod
    def validate_items(cls, v):
        """Validar que items sea una lista"""
        if not isinstance(v, list):
            raise ValueError("El campo 'items' debe ser una lista")
        if len(v) == 0:
            raise ValueError("El pedido debe contener al menos un producto")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "product_id": "123e4567-e89b-12d3-a456-426614174000",
                        "quantity": 1
                    }
                ],
                "shipping_address": "Calle 123, Ciudad",
                "notes": "Notas adicionales"
            }
        }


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
    total_points_earned: float
    total_points_redeemed: float
    active_pqrs: int



