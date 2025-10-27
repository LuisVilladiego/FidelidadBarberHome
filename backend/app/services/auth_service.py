from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import secrets
import string
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.exceptions import AuthenticationError, ValidationError
from app.models import User, OTPCode
from app.schemas import UserCreate, UserLogin, OTPRequest, OTPVerify
import logging

logger = logging.getLogger(__name__)

# Configurar contexto de contraseñas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AuthService:
    """Servicio de autenticación"""
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verificar contraseña"""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        """Generar hash de contraseña"""
        return pwd_context.hash(password)
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Crear token de acceso JWT"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(data: dict) -> str:
        """Crear token de refresco JWT"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> dict:
        """Verificar y decodificar token JWT"""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return payload
        except JWTError:
            raise AuthenticationError("Token inválido")
    
    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
        """Autenticar usuario"""
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return None
        if not AuthService.verify_password(password, user.password_hash):
            return None
        return user
    
    @staticmethod
    def register_user(db: Session, user_data: UserCreate) -> User:
        """Registrar nuevo usuario"""
        # Verificar si el email ya existe
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise ValidationError("El email ya está registrado")
        
        # Verificar si el teléfono ya existe
        existing_phone = db.query(User).filter(User.phone == user_data.phone).first()
        if existing_phone:
            raise ValidationError("El teléfono ya está registrado")
        
        # Crear usuario
        hashed_password = AuthService.get_password_hash(user_data.password)
        user = User(
            email=user_data.email,
            phone=user_data.phone,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            password_hash=hashed_password
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        logger.info(f"Usuario registrado: {user.email}")
        return user
    
    @staticmethod
    def generate_otp_code() -> str:
        """Generar código OTP de 6 dígitos"""
        return ''.join(secrets.choice(string.digits) for _ in range(6))
    
    @staticmethod
    def create_otp(db: Session, phone: str) -> str:
        """Crear código OTP para verificación"""
        # Generar código
        code = AuthService.generate_otp_code()
        
        # Eliminar códigos anteriores para este teléfono
        db.query(OTPCode).filter(OTPCode.phone == phone).delete()
        
        # Crear nuevo código
        otp = OTPCode(
            phone=phone,
            code=code,
            expires_at=datetime.utcnow() + timedelta(minutes=10)
        )
        
        db.add(otp)
        db.commit()
        
        logger.info(f"Código OTP generado para {phone}")
        return code
    
    @staticmethod
    def verify_otp(db: Session, phone: str, code: str) -> bool:
        """Verificar código OTP"""
        otp = db.query(OTPCode).filter(
            OTPCode.phone == phone,
            OTPCode.code == code,
            OTPCode.is_used == False,
            OTPCode.expires_at > datetime.utcnow()
        ).first()
        
        if not otp:
            return False
        
        # Marcar como usado
        otp.is_used = True
        db.commit()
        
        logger.info(f"Código OTP verificado para {phone}")
        return True
    
    @staticmethod
    def verify_user(db: Session, user_id: str) -> User:
        """Verificar usuario después de OTP"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValidationError("Usuario no encontrado")
        
        user.is_verified = True
        db.commit()
        
        logger.info(f"Usuario verificado: {user.email}")
        return user



