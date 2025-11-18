from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional
from app.utils.password_validator import PasswordValidator
from datetime import timedelta, datetime, timezone
import logging

from app.core.database import get_db
from app.core.config import settings
from app.core.exceptions import AuthenticationError, ValidationError
from app.services.auth_service import AuthService
from app.utils.password_validator import (
    validate_password_for_user, 
    PasswordValidationError
)
from app.schemas import (
    UserCreate, UserLogin, UserResponse, Token, OTPRequest, OTPVerify,
    EmailOTPRequest, EmailOTPVerify, UserUpdate, PasswordChange,
    PasswordResetRequest, PasswordResetVerify, PasswordResetConfirm
)
from pydantic import BaseModel
from app.models import User, UserRole, OTPCode
from app.services.sms_service import sms_service
from app.services.email_service import email_service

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
    except AuthenticationError:
        raise
    except Exception as e:
        logger.error(f"Error verificando token: {e}")
        raise AuthenticationError("Token inválido")
    
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise AuthenticationError("Usuario no encontrado")
        return user
    except AuthenticationError:
        raise
    except Exception as e:
        logger.error(f"Error consultando usuario: {e}")
        raise AuthenticationError("Error al obtener información del usuario")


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
    """Registrar nuevo usuario y enviar código de verificación por email"""
    try:
        # El teléfono ya está validado y normalizado en el schema
        user = AuthService.register_user(db, user_data)
        
        # Enviar SMS de bienvenida y confirmación de registro
        try:
            from app.services.sms_service import sms_service
            await sms_service.send_points_notification(
                phone=user.phone,
                amount=0,
                action="Bienvenido a BarberHome",
                current_balance=0,
                description=f"Tu cuenta ha sido creada exitosamente. Tu número de teléfono {user.phone} ha sido verificado y está listo para recibir notificaciones."
            )
            logger.info(f"✅ SMS de bienvenida enviado a {user.phone}")
        except Exception as e:
            logger.warning(f"⚠️  No se pudo enviar SMS de bienvenida: {e}")
            # Continuar aunque falle el SMS
        
        # Enviar código de verificación por email automáticamente
        try:
            code = AuthService.create_email_otp(db, user.email)
            
            # MOSTRAR EL CÓDIGO EN LA TERMINAL INMEDIATAMENTE
            logger.info("=" * 70)
            logger.info(f"🔑 CÓDIGO DE VERIFICACIÓN DE EMAIL (REGISTRO)")
            logger.info("=" * 70)
            logger.info(f"Email: {user.email}")
            logger.info(f"CÓDIGO OTP (6 DÍGITOS): {code}")
            logger.info("=" * 70)
            
            email_sent = await email_service.send_verification_email(
                email=user.email,
                code=code,
                name=f"{user.first_name} {user.last_name}"
            )
            if email_sent and email_service.smtp_configured:
                logger.info(f"✅ Email de verificación enviado a {user.email}")
            else:
                logger.info(f"📧 Código de verificación mostrado en terminal (SMTP no configurado)")
        except Exception as e:
            logger.warning(f"No se pudo enviar el código de verificación por email: {e}")
            logger.info(f"📧 Código de verificación mostrado en terminal como respaldo")
            # Continuar aunque falle el envío del email
        
        logger.info(f"✅ Usuario registrado exitosamente: {user.email} - Teléfono: {user.phone}")
        return user
    except ValidationError as e:
        logger.error(f"Error de validación en registro: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=e.message
        )
    except ValueError as e:
        # Capturar errores de validación de Pydantic (teléfono, contraseña, etc.)
        logger.error(f"Error de validación en registro: {str(e)}")
        # El mensaje de ValueError ya viene validado y amigable desde los validators
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        from app.utils.error_messages import UserFriendlyError
        logger.error(f"Error inesperado en registro: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=UserFriendlyError.GENERIC_ERROR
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
            await sms_service.send_otp(otp_request.phone, code)
        else:
            # En desarrollo, logear el código (asegurarse de que siempre sea de 6 dígitos)
            logger.info(f"🔑 CÓDIGO OTP para {otp_request.phone}: {code} (6 dígitos)")
        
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
    """Verificar código OTP y marcar usuario como verificado"""
    is_valid = AuthService.verify_otp(db, otp_verify.phone, otp_verify.code)
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Código OTP inválido o expirado"
        )
    
    # Buscar el usuario por teléfono y marcarlo como verificado
    user = db.query(User).filter(User.phone == otp_verify.phone).first()
    if user:
        user.is_verified = True
        db.commit()
        logger.info(f"Usuario {user.email} verificado exitosamente")
    
    return {"message": "Código OTP verificado correctamente. Tu cuenta ha sido verificada."}


@router.post("/request-email-otp")
async def request_email_otp(
    email_otp_request: EmailOTPRequest,
    db: Session = Depends(get_db)
):
    """Solicitar código OTP para verificación de email"""
    try:
        # Verificar que el email exista en el sistema
        user = db.query(User).filter(User.email == email_otp_request.email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Email no registrado en el sistema"
            )
        
        # Generar código OTP
        code = AuthService.create_email_otp(db, email_otp_request.email)
        
        # MOSTRAR EL CÓDIGO EN LA TERMINAL INMEDIATAMENTE
        logger.info("=" * 70)
        logger.info(f"🔑 CÓDIGO DE VERIFICACIÓN DE EMAIL (SOLICITADO)")
        logger.info("=" * 70)
        logger.info(f"Email: {email_otp_request.email}")
        logger.info(f"CÓDIGO OTP (6 DÍGITOS): {code}")
        logger.info("=" * 70)
        
        # Enviar email con el código
        email_sent = False
        try:
            email_sent = await email_service.send_verification_email(
                email=email_otp_request.email,
                code=code,
                name=f"{user.first_name} {user.last_name}"
            )
        except Exception as e:
            logger.error(f"Error enviando email: {e}")
            logger.warning("El código se mostrará en la terminal como respaldo")
        
        if email_sent and email_service.smtp_configured:
            return {"message": "Código de verificación enviado a tu correo electrónico. Revisa tu bandeja de entrada.", "email": email_otp_request.email}
        else:
            return {"message": "Código de verificación generado. Revisa la terminal del backend para ver el código (SMTP no configurado).", "email": email_otp_request.email}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error enviando código OTP por email: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error enviando código de verificación"
        )


@router.post("/verify-email-otp")
async def verify_email_otp(
    email_otp_verify: EmailOTPVerify,
    db: Session = Depends(get_db)
):
    """Verificar código OTP de email y marcar email como verificado"""
    is_valid = AuthService.verify_email_otp(db, email_otp_verify.email, email_otp_verify.code)
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Código OTP inválido o expirado"
        )
    
    # Buscar el usuario por email y marcarlo como verificado
    user = db.query(User).filter(User.email == email_otp_verify.email).first()
    if user:
        user.email_verified = True
        db.commit()
        logger.info(f"Email {user.email} verificado exitosamente")
    
    return {"message": "Código OTP verificado correctamente. Tu correo electrónico ha sido verificado."}


@router.post("/login", response_model=Token)
async def login(
    user_credentials: UserLogin,
    db: Session = Depends(get_db)
):
    """Iniciar sesión"""
    try:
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
        try:
            user.last_login = datetime.now(timezone.utc)
            db.commit()
        except Exception as e:
            logger.warning(f"Error actualizando last_login: {e}")
            db.rollback()
            # Continuar aunque falle la actualización de last_login
        
        # Crear tokens
        try:
            # Asegurar que role tenga un valor válido
            role_value = user.role.value if user.role else "client"
            access_token = AuthService.create_access_token(
                data={"sub": str(user.id), "email": user.email, "role": role_value}
            )
            refresh_token = AuthService.create_refresh_token(
                data={"sub": str(user.id)}
            )
        except Exception as e:
            logger.error(f"Error creando tokens: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al generar tokens de autenticación"
            )
        
        logger.info(f"Usuario logueado: {user.email}")
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        error_message = str(e)
        logger.error(f"Error inesperado en login: {error_message}", exc_info=True)
        logger.error(f"Traceback completo:\n{error_trace}")
        
        # En producción, no exponer detalles del error
        detail = "Error al iniciar sesión. Por favor intenta nuevamente."
        if settings.DEBUG:
            detail = f"Error al iniciar sesión: {error_message}"
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail
        )


class RefreshTokenRequest(BaseModel):
    refresh_token: str


@router.post("/refresh", response_model=Token)
async def refresh_token(
    body: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """Renovar token de acceso"""
    try:
        payload = AuthService.verify_token(body.refresh_token)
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
            "refresh_token": body.refresh_token,
            "token_type": "bearer"
        }
        
    except Exception as e:
        from app.utils.error_messages import UserFriendlyError
        logger.error(f"Error refrescando token: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=UserFriendlyError.SESSION_EXPIRED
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


@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Cambiar contraseña del usuario actual"""
    try:
        db.refresh(current_user)  # Asegurar que tenemos los datos más recientes
        
        # Verificar que la contraseña actual sea correcta
        if not AuthService.verify_password(password_data.current_password, current_user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Contraseña actual incorrecta"
            )
        
        # Verificar que la nueva contraseña sea diferente a la actual
        if password_data.current_password == password_data.new_password:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="La nueva contraseña debe ser diferente a la contraseña actual"
            )
        
        # Validar la nueva contraseña con criterios de seguridad de Google
        # Incluyendo información del usuario para evitar información personal
        try:
            validate_password_for_user(
                password=password_data.new_password,
                first_name=current_user.first_name,
                last_name=current_user.last_name,
                email=current_user.email,
                phone=current_user.phone
            )
        except PasswordValidationError as e:
            error_message = "; ".join(e.errors) if e.errors else e.message
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Criterios de seguridad no cumplidos: {error_message}"
            )
        
        # Generar nuevo hash de contraseña
        new_password_hash = AuthService.get_password_hash(password_data.new_password)
        logger.info(f"Hash generado para usuario {current_user.email}. Hash anterior: {current_user.password_hash[:20]}...")
        
        # Guardar el hash anterior para verificar después
        old_hash = current_user.password_hash
        
        # Actualizar la contraseña
        current_user.password_hash = new_password_hash
        logger.debug(f"Nuevo hash asignado: {new_password_hash[:20]}...")
        
        # Asegurar que el objeto esté en la sesión y hacer commit
        db.add(current_user)
        db.commit()
        logger.debug("Commit realizado")
        
        # Hacer refresh y verificar
        db.refresh(current_user)
        logger.info(f"Hash después del refresh: {current_user.password_hash[:20]}...")
        
        # Verificar que realmente se actualizó
        if current_user.password_hash == old_hash:
            logger.error(f"Error: La contraseña no se actualizó para usuario {current_user.email}. Hash sigue siendo el mismo.")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al actualizar la contraseña. Por favor intente nuevamente."
            )
        
        # Verificar que la nueva contraseña funciona
        password_valid = AuthService.verify_password(password_data.new_password, current_user.password_hash)
        logger.info(f"Verificación de nueva contraseña: {password_valid}")
        
        if not password_valid:
            logger.error(f"Error: La nueva contraseña no es válida para usuario {current_user.email}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al verificar la nueva contraseña. Por favor intente nuevamente."
            )
        
        logger.info(f"Contraseña cambiada exitosamente para usuario: {current_user.email}")
        return {"message": "Contraseña actualizada correctamente"}
        
    except HTTPException:
        # Re-lanzar HTTPException sin modificar
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error cambiando contraseña para usuario {current_user.email}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al cambiar la contraseña. Por favor intente nuevamente."
        )


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_active_user)
):
    """Cerrar sesión (invalidar token en el cliente)"""
    # En una implementación más avanzada, podrías mantener una lista de tokens revocados
    logger.info(f"Usuario deslogueado: {current_user.email}")
    return {"message": "Sesión cerrada correctamente"}


class PasswordStrengthRequest(BaseModel):
    """Request para verificar fortaleza de contraseña"""
    password: str


@router.post("/check-password-strength")
async def check_password_strength(
    request: PasswordStrengthRequest,
    db: Session = Depends(get_db),
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False))
):
    """
    Verificar la fortaleza de una contraseña sin guardarla.
    Útil para mostrar feedback en tiempo real al usuario.
    Si el usuario está autenticado, también valida contra su información personal.
    """
    user_data = None
    
    # Intentar obtener usuario si hay token
    if credentials:
        try:
            current_user = get_current_active_user(credentials, db)
            user_data = {
                "first_name": current_user.first_name,
                "last_name": current_user.last_name,
                "email": current_user.email,
                "phone": current_user.phone
            }
        except:
            # Si falla la autenticación, continuar sin información del usuario
            pass
    
    # Obtener análisis de fortaleza
    strength_analysis = PasswordValidator.validate_password_strength(request.password)
    
    # Validar con información del usuario si está disponible
    if user_data:
        is_valid, errors = PasswordValidator.validate_password(
            request.password,
            user_data
        )
        strength_analysis["is_valid"] = is_valid
        strength_analysis["errors"] = errors
    
    return strength_analysis


@router.post("/request-password-reset")
async def request_password_reset(
    reset_request: PasswordResetRequest,
    db: Session = Depends(get_db)
):
    """Solicitar recuperación de contraseña - enviar código por email o SMS"""
    try:
        user = None
        
        # Buscar usuario por email o teléfono
        if reset_request.email:
            user = db.query(User).filter(User.email == reset_request.email).first()
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="El correo electrónico no está registrado en el sistema. Por favor verifica que lo hayas ingresado correctamente."
                )
            
            # Generar código OTP para recuperación por email
            code = AuthService.create_email_otp(db, reset_request.email)
            
            # MOSTRAR EL CÓDIGO EN LA TERMINAL INMEDIATAMENTE
            logger.info("=" * 70)
            logger.info(f"🔑 CÓDIGO DE RECUPERACIÓN DE CONTRASEÑA (EMAIL)")
            logger.info("=" * 70)
            logger.info(f"Email: {reset_request.email}")
            logger.info(f"CÓDIGO OTP (6 DÍGITOS): {code}")
            logger.info("=" * 70)
            
            # Enviar email con el código
            email_sent = False
            try:
                email_sent = await email_service.send_password_reset_email(
                    email=reset_request.email,
                    code=code,
                    name=f"{user.first_name} {user.last_name}"
                )
            except Exception as e:
                logger.error(f"Error enviando email de recuperación: {e}")
                logger.warning("El código se mostrará en la terminal como respaldo")
            
            if email_sent and email_service.smtp_configured:
                return {
                    "message": "Se ha enviado un código de recuperación a tu correo electrónico. Revisa tu bandeja de entrada."
                }
            else:
                return {
                    "message": "Código de recuperación generado. Revisa la terminal del backend para ver el código (SMTP no configurado)."
                }
        
        elif reset_request.phone:
            # El teléfono ya está normalizado en el schema
            user = db.query(User).filter(User.phone == reset_request.phone).first()
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="El número de teléfono no está registrado en el sistema. Por favor verifica que lo hayas ingresado correctamente."
                )
            
            # Generar código OTP para recuperación por teléfono
            code = AuthService.create_otp(db, reset_request.phone)
            
            # MOSTRAR EL CÓDIGO EN LA TERMINAL INMEDIATAMENTE
            logger.info("=" * 70)
            logger.info(f"🔑 CÓDIGO DE RECUPERACIÓN DE CONTRASEÑA (SMS)")
            logger.info("=" * 70)
            logger.info(f"Teléfono: {reset_request.phone}")
            logger.info(f"CÓDIGO OTP (6 DÍGITOS): {code}")
            logger.info("=" * 70)
            
            # Enviar SMS con el código
            try:
                from app.services.sms_service import sms_service
                message = f"BarberHome - Recuperación de contraseña\nTu código de recuperación es: {code}\nVálido por 10 minutos."
                
                if sms_service.client:
                    await sms_service.send_otp(reset_request.phone, code)
                else:
                    logger.warning("⚠️  Cliente Twilio no disponible, código mostrado arriba")
            except Exception as e:
                logger.error(f"Error enviando SMS de recuperación: {e}")
                # El código ya se mostró arriba
            
            return {
                "message": f"Se ha enviado un código de recuperación por SMS a {reset_request.phone}. Revisa la terminal del backend para ver el código (en desarrollo)."
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error procesando solicitud de recuperación de contraseña: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error procesando solicitud de recuperación. Por favor intenta más tarde."
        )


@router.post("/verify-reset-code")
async def verify_reset_code(
    reset_verify: PasswordResetVerify,
    db: Session = Depends(get_db)
):
    """Verificar código de recuperación de contraseña (por email o teléfono, sin consumirlo)"""
    try:
        otp = None
        user = None
        
        # Verificar código según el método (email o teléfono)
        if reset_verify.email:
            otp = db.query(OTPCode).filter(
                OTPCode.email == reset_verify.email,
                OTPCode.code == reset_verify.code,
                OTPCode.otp_type == 'email',
                OTPCode.is_used == False,
                OTPCode.expires_at > datetime.now(timezone.utc)
            ).first()
            
            if not otp:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Código inválido o expirado"
                )
            
            user = db.query(User).filter(User.email == reset_verify.email).first()
            
        elif reset_verify.phone:
            # El teléfono ya está normalizado en el schema
            otp = db.query(OTPCode).filter(
                OTPCode.phone == reset_verify.phone,
                OTPCode.code == reset_verify.code,
                OTPCode.otp_type == 'phone',
                OTPCode.is_used == False,
                OTPCode.expires_at > datetime.now(timezone.utc)
            ).first()
            
            if not otp:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Código inválido o expirado"
                )
            
            user = db.query(User).filter(User.phone == reset_verify.phone).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )
        
        return {"message": "Código verificado correctamente", "verified": True}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error verificando código de recuperación: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error verificando código"
        )


@router.post("/reset-password")
async def reset_password(
    reset_confirm: PasswordResetConfirm,
    db: Session = Depends(get_db)
):
    """Establecer nueva contraseña después de verificar código (por email o teléfono)"""
    try:
        otp = None
        user = None
        
        # Verificar código según el método (email o teléfono)
        if reset_confirm.email:
            otp = db.query(OTPCode).filter(
                OTPCode.email == reset_confirm.email,
                OTPCode.code == reset_confirm.code,
                OTPCode.otp_type == 'email',
                OTPCode.is_used == False,
                OTPCode.expires_at > datetime.now(timezone.utc)
            ).first()
            
            if not otp:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Código inválido o expirado"
                )
            
            user = db.query(User).filter(User.email == reset_confirm.email).first()
            
        elif reset_confirm.phone:
            # El teléfono ya está normalizado en el schema
            otp = db.query(OTPCode).filter(
                OTPCode.phone == reset_confirm.phone,
                OTPCode.code == reset_confirm.code,
                OTPCode.otp_type == 'phone',
                OTPCode.is_used == False,
                OTPCode.expires_at > datetime.now(timezone.utc)
            ).first()
            
            if not otp:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Código inválido o expirado"
                )
            
            user = db.query(User).filter(User.phone == reset_confirm.phone).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado"
            )
        
        # Validar la nueva contraseña con criterios de seguridad de Google
        try:
            validate_password_for_user(
                password=reset_confirm.new_password,
                first_name=user.first_name,
                last_name=user.last_name,
                email=user.email,
                phone=user.phone
            )
        except PasswordValidationError as e:
            error_message = "; ".join(e.errors) if e.errors else e.message
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Criterios de seguridad no cumplidos: {error_message}"
            )
        
        # Verificar que la nueva contraseña sea diferente a la actual
        if AuthService.verify_password(reset_confirm.new_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="La nueva contraseña debe ser diferente a la contraseña actual"
            )
        
        # Marcar el código como usado
        otp.is_used = True
        
        # Generar nuevo hash de contraseña
        new_password_hash = AuthService.get_password_hash(reset_confirm.new_password)
        
        # Actualizar la contraseña
        user.password_hash = new_password_hash
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Verificar que la nueva contraseña funciona
        password_valid = AuthService.verify_password(reset_confirm.new_password, user.password_hash)
        if not password_valid:
            logger.error(f"Error: La nueva contraseña no es válida para usuario {user.email}")
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al establecer la nueva contraseña. Por favor intente nuevamente."
            )
        
        # Enviar SMS de confirmación de cambio de contraseña
        try:
            from app.services.sms_service import sms_service
            await sms_service.send_points_notification(
                phone=user.phone,
                amount=0,
                action="Contraseña restablecida",
                current_balance=None,
                description="Tu contraseña ha sido restablecida exitosamente. Si no realizaste este cambio, contacta a soporte inmediatamente."
            )
            logger.info(f"✅ SMS de confirmación de cambio de contraseña enviado a {user.phone}")
        except Exception as e:
            logger.warning(f"⚠️  No se pudo enviar SMS de confirmación: {e}")
        
        logger.info(f"Contraseña restablecida exitosamente para usuario: {user.email}")
        return {"message": "Contraseña restablecida correctamente. Ya puedes iniciar sesión con tu nueva contraseña."}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error restableciendo contraseña: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al restablecer la contraseña. Por favor intente nuevamente."
        )


