from passlib.context import CryptContext
import bcrypt
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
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
try:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
except Exception as e:
    logger.warning(f"Error inicializando CryptContext: {e}")
    pwd_context = None


class AuthService:
    """Servicio de autenticación"""
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verificar contraseña"""
        try:
            # Intentar con passlib primero
            if pwd_context:
                return pwd_context.verify(plain_password, hashed_password)
        except Exception as e:
            logger.warning(f"Error con passlib, intentando bcrypt directo: {e}")
        
        # Fallback: usar bcrypt directamente
        try:
            # Asegurar que la contraseña no exceda 72 bytes
            password_bytes = plain_password.encode('utf-8')
            if len(password_bytes) > 72:
                password_bytes = password_bytes[:72]
            
            # Verificar el hash
            hashed_bytes = hashed_password.encode('utf-8')
            return bcrypt.checkpw(password_bytes, hashed_bytes)
        except Exception as e:
            logger.error(f"Error verificando contraseña con bcrypt: {e}")
            return False
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        """Generar hash de contraseña"""
        # Asegurar que la contraseña no exceda 72 bytes para bcrypt
        password_bytes = password.encode('utf-8')
        if len(password_bytes) > 72:
            password_bytes = password_bytes[:72]
            password = password_bytes.decode('utf-8', errors='ignore')
        
        try:
            # Intentar con passlib primero
            if pwd_context:
                hashed = pwd_context.hash(password)
                logger.debug("Hash generado con passlib")
                return hashed
        except Exception as e:
            logger.warning(f"Error con passlib, usando bcrypt directo: {e}")
        
        # Fallback: usar bcrypt directamente
        try:
            salt = bcrypt.gensalt()
            hash_bytes = bcrypt.hashpw(password_bytes, salt)
            hashed = hash_bytes.decode('utf-8')
            logger.debug("Hash generado con bcrypt directo")
            return hashed
        except Exception as e:
            logger.error(f"Error generando hash con bcrypt: {e}")
            raise ValueError(f"No se pudo generar el hash de la contraseña: {e}")
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Crear token de acceso JWT"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(data: dict) -> str:
        """Crear token de refresco JWT"""
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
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
        # Normalizar email
        email_normalized = email.lower().strip() if email else ""
        if not email_normalized:
            return None
        
        try:
            # Buscar usuario (case-insensitive usando func.lower)
            from sqlalchemy import func
            user = db.query(User).filter(func.lower(User.email) == email_normalized).first()
        except Exception as e:
            logger.error(f"Error consultando base de datos para email {email}: {e}", exc_info=True)
            # Si hay un error de base de datos, devolver None en lugar de lanzar excepción
            # El endpoint manejará esto como credenciales incorrectas
            return None
        
        if not user:
            logger.debug(f"Usuario no encontrado: {email}")
            return None
        
        # Verificar contraseña
        if not user.password_hash:
            logger.warning(f"Usuario {email} no tiene password_hash")
            return None
        
        try:
            if not AuthService.verify_password(password, user.password_hash):
                logger.debug(f"Contraseña incorrecta para usuario: {email}")
                return None
        except Exception as e:
            logger.error(f"Error verificando contraseña para usuario {email}: {e}", exc_info=True)
            # Si hay un error verificando la contraseña, tratar como credenciales incorrectas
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
        
        # Crear usuario (sin verificar inicialmente)
        hashed_password = AuthService.get_password_hash(user_data.password)
        user = User(
            email=user_data.email,
            phone=user_data.phone,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            password_hash=hashed_password,
            is_verified=False,  # No verificado por teléfono
            email_verified=False  # No verificado por email
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        logger.info(f"Usuario registrado: {user.email} (sin verificar)")
        return user
    
    @staticmethod
    def generate_otp_code() -> str:
        """Generar código OTP de 6 dígitos"""
        # Generar código de 6 dígitos aleatorios
        # Usar zfill para asegurar que siempre tenga exactamente 6 dígitos
        # (por si acaso hay algún problema con la generación)
        code = ''.join(str(secrets.randbelow(10)) for _ in range(6))
        # Asegurarse de que siempre tenga exactamente 6 caracteres
        return code.zfill(6)
    
    @staticmethod
    def create_otp(db: Session, phone: str) -> str:
        """Crear código OTP para verificación por teléfono"""
        # Generar código
        code = AuthService.generate_otp_code()
        
        # Eliminar códigos anteriores para este teléfono
        db.query(OTPCode).filter(
            OTPCode.phone == phone,
            OTPCode.otp_type == 'phone'
        ).delete()
        
        # Crear nuevo código
        otp = OTPCode(
            phone=phone,
            email=None,
            otp_type='phone',
            code=code,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=10)
        )
        
        db.add(otp)
        db.commit()
        
        logger.info(f"Código OTP generado para teléfono {phone}")
        return code
    
    @staticmethod
    def create_email_otp(db: Session, email: str) -> str:
        """Crear código OTP para verificación por email"""
        # Generar código
        code = AuthService.generate_otp_code()
        
        # Eliminar códigos anteriores para este email
        db.query(OTPCode).filter(
            OTPCode.email == email,
            OTPCode.otp_type == 'email'
        ).delete()
        
        # Crear nuevo código
        otp = OTPCode(
            phone=None,
            email=email,
            otp_type='email',
            code=code,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=10)
        )
        
        db.add(otp)
        db.commit()
        
        logger.info(f"Código OTP generado para email {email}")
        return code
    
    @staticmethod
    def verify_otp(db: Session, phone: str, code: str) -> bool:
        """Verificar código OTP por teléfono"""
        otp = db.query(OTPCode).filter(
            OTPCode.phone == phone,
            OTPCode.code == code,
            OTPCode.otp_type == 'phone',
            OTPCode.is_used == False,
            OTPCode.expires_at > datetime.now(timezone.utc)
        ).first()
        
        if not otp:
            return False
        
        # Marcar como usado
        otp.is_used = True
        db.commit()
        
        logger.info(f"Código OTP verificado para teléfono {phone}")
        return True
    
    @staticmethod
    def verify_email_otp(db: Session, email: str, code: str) -> bool:
        """Verificar código OTP por email"""
        otp = db.query(OTPCode).filter(
            OTPCode.email == email,
            OTPCode.code == code,
            OTPCode.otp_type == 'email',
            OTPCode.is_used == False,
            OTPCode.expires_at > datetime.now(timezone.utc)
        ).first()
        
        if not otp:
            return False
        
        # Marcar como usado
        otp.is_used = True
        db.commit()
        
        logger.info(f"Código OTP verificado para email {email}")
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



