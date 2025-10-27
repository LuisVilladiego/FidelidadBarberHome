from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional
from datetime import timedelta
import logging

from app.core.database import get_db
from app.core.config import settings
from app.core.exceptions import AuthenticationError, ValidationError
from app.services.auth_service import AuthService
from app.schemas import (
    UserCreate, UserLogin, UserResponse, Token, OTPRequest, OTPVerify,
    UserUpdate
)
from app.models import User, UserRole
from app.services.sms_service import SMSService

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Obtener usuario actual desde token JWT"""
    try:
        payload = AuthService.verify_token(credentials.credentials)
        user_id = payload.get("sub")
        if user_id is None:
            raise AuthenticationError("Token inválido")
    except Exception:
        raise AuthenticationError("Token inválido")
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise AuthenticationError("Usuario no encontrado")
    
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Obtener usuario activo actual"""
    if not current_user.is_active:
        raise AuthenticationError("Usuario inactivo")
    return current_user


def get_admin_user(current_user: User = Depends(get_current_active_user)) -> User:
    """Obtener usuario administrador"""
    if current_user.role != UserRole.ADMIN:
        raise AuthenticationError("Se requieren permisos de administrador")
    return current_user


@router.post("/register", response_model=UserResponse)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """Registrar nuevo usuario"""
    try:
        user = AuthService.register_user(db, user_data)
        return user
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=e.message
        )


@router.post("/request-otp")
async def request_otp(
    otp_request: OTPRequest,
    db: Session = Depends(get_db)
):
    """Solicitar código OTP para verificación"""
    try:
        # Generar código OTP
        code = AuthService.create_otp(db, otp_request.phone)
        
        # Enviar SMS (en producción)
        if settings.TWILIO_ACCOUNT_SID:
            await SMSService.send_otp(otp_request.phone, code)
        else:
            # En desarrollo, logear el código
            logger.info(f"Código OTP para {otp_request.phone}: {code}")
        
        return {"message": "Código OTP enviado", "phone": otp_request.phone}
    except Exception as e:
        logger.error(f"Error enviando OTP: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error enviando código OTP"
        )


@router.post("/verify-otp")
async def verify_otp(
    otp_verify: OTPVerify,
    db: Session = Depends(get_db)
):
    """Verificar código OTP"""
    is_valid = AuthService.verify_otp(db, otp_verify.phone, otp_verify.code)
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Código OTP inválido o expirado"
        )
    
    return {"message": "Código OTP verificado correctamente"}


@router.post("/login", response_model=Token)
async def login(
    user_credentials: UserLogin,
    db: Session = Depends(get_db)
):
    """Iniciar sesión"""
    user = AuthService.authenticate_user(db, user_credentials.email, user_credentials.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuario inactivo"
        )
    
    # Actualizar último login
    from datetime import datetime
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Crear tokens
    access_token = AuthService.create_access_token(
        data={"sub": str(user.id), "email": user.email, "role": user.role.value}
    )
    refresh_token = AuthService.create_refresh_token(
        data={"sub": str(user.id)}
    )
    
    logger.info(f"Usuario logueado: {user.email}")
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_token: str,
    db: Session = Depends(get_db)
):
    """Renovar token de acceso"""
    try:
        payload = AuthService.verify_token(refresh_token)
        if payload.get("type") != "refresh":
            raise AuthenticationError("Token de refresco inválido")
        
        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user or not user.is_active:
            raise AuthenticationError("Usuario no encontrado o inactivo")
        
        # Crear nuevo token de acceso
        access_token = AuthService.create_access_token(
            data={"sub": str(user.id), "email": user.email, "role": user.role.value}
        )
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
        
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de refresco inválido"
        )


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
                detail="El teléfono ya está en uso"
            )
    
    # Actualizar campos
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    
    logger.info(f"Usuario actualizado: {current_user.email}")
    return current_user


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_active_user)
):
    """Cerrar sesión (invalidar token en el cliente)"""
    # En una implementación más avanzada, podrías mantener una lista de tokens revocados
    logger.info(f"Usuario deslogueado: {current_user.email}")
    return {"message": "Sesión cerrada correctamente"}



