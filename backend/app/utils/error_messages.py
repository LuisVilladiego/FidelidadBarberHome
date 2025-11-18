"""
Utilidades para generar mensajes de error amigables para el usuario
sin exponer información sensible del sistema.
"""

from typing import Optional


class UserFriendlyError:
    """Clase para generar mensajes de error amigables"""
    
    # Mensajes genéricos
    GENERIC_ERROR = "Ha ocurrido un error. Por favor intenta nuevamente."
    SERVER_ERROR = "El servidor no está disponible en este momento. Por favor intenta más tarde."
    VALIDATION_ERROR = "Por favor verifica que los datos ingresados sean correctos."
    NOT_FOUND = "El recurso solicitado no fue encontrado."
    UNAUTHORIZED = "No tienes permisos para realizar esta acción."
    FORBIDDEN = "No tienes autorización para acceder a este recurso."
    
    # Mensajes de autenticación
    INVALID_CREDENTIALS = "Email o contraseña incorrectos. Por favor verifica tus credenciales."
    ACCOUNT_INACTIVE = "Tu cuenta está inactiva. Por favor contacta al administrador."
    ACCOUNT_NOT_VERIFIED = "Tu cuenta no ha sido verificada. Por favor verifica tu email o teléfono."
    SESSION_EXPIRED = "Tu sesión ha expirado. Por favor inicia sesión nuevamente."
    
    # Mensajes de registro
    EMAIL_ALREADY_EXISTS = "Este email ya está registrado. Por favor usa otro email o inicia sesión."
    PHONE_ALREADY_EXISTS = "Este número de teléfono ya está registrado. Por favor usa otro número."
    WEAK_PASSWORD = "La contraseña no cumple con los requisitos de seguridad."
    INVALID_EMAIL = "El email ingresado no es válido."
    INVALID_PHONE = "El número de teléfono ingresado no es válido."
    
    # Mensajes de pedidos
    ORDER_EMPTY = "Tu pedido está vacío. Por favor agrega al menos un producto."
    PRODUCT_NOT_FOUND = "Uno de los productos seleccionados no está disponible."
    PRODUCT_UNAVAILABLE = "Este producto no está disponible en este momento."
    INSUFFICIENT_STOCK = "No hay suficiente stock disponible para este producto."
    INSUFFICIENT_STOCK_WITH_NAME = "No hay suficiente stock disponible para '{product_name}'."
    INSUFFICIENT_POINTS = "No tienes suficientes puntos para realizar este pedido."
    ORDER_NOT_FOUND = "El pedido solicitado no fue encontrado."
    ORDER_CANNOT_CANCEL = "Este pedido no puede ser cancelado en su estado actual."
    INVALID_ORDER_STATUS = "El estado del pedido seleccionado no es válido."
    
    # Mensajes de QR
    QR_NOT_FOUND = "El código QR escaneado no es válido o no existe."
    QR_ALREADY_USED = "Este código QR ya ha sido utilizado."
    QR_EXPIRED = "Este código QR ha expirado."
    QR_INACTIVE = "Este código QR no está activo."
    QR_LIMIT_REACHED = "Este código QR ha alcanzado su límite de usos."
    INVALID_QR_FORMAT = "El formato del código QR no es válido."
    
    # Mensajes de puntos
    POINTS_ERROR = "Ha ocurrido un error al procesar los puntos. Por favor intenta nuevamente."
    INSUFFICIENT_BALANCE = "No tienes suficientes puntos en tu cuenta."
    
    # Mensajes de productos
    PRODUCT_NOT_AVAILABLE = "Este producto no está disponible en este momento."
    
    # Mensajes de perfil
    PROFILE_UPDATE_ERROR = "No se pudo actualizar tu perfil. Por favor intenta nuevamente."
    PASSWORD_CHANGE_ERROR = "No se pudo cambiar la contraseña. Verifica que la contraseña actual sea correcta."
    PASSWORD_MISMATCH = "Las contraseñas no coinciden."
    PASSWORD_SAME = "La nueva contraseña debe ser diferente a la contraseña actual."
    
    # Mensajes de foto de perfil
    INVALID_IMAGE_TYPE = "El tipo de archivo no es válido. Solo se permiten imágenes (JPEG, PNG, GIF, WebP)."
    IMAGE_TOO_LARGE = "La imagen es demasiado grande. El tamaño máximo permitido es 5MB."
    IMAGE_UPLOAD_ERROR = "No se pudo subir la imagen. Por favor intenta nuevamente."
    IMAGE_DELETE_ERROR = "No se pudo eliminar la imagen. Por favor intenta nuevamente."
    
    # Mensajes de OTP
    OTP_INVALID = "El código de verificación ingresado no es válido."
    OTP_EXPIRED = "El código de verificación ha expirado. Por favor solicita uno nuevo."
    OTP_NOT_SENT = "No se pudo enviar el código de verificación. Por favor intenta nuevamente."
    
    # Mensajes de PQRS
    PQRS_CREATE_ERROR = "No se pudo crear tu solicitud. Por favor intenta nuevamente."
    PQRS_NOT_FOUND = "La solicitud solicitada no fue encontrada."
    
    @staticmethod
    def sanitize_error(error: Exception) -> str:
        """
        Sanitiza un error para no exponer información sensible.
        Retorna un mensaje genérico si el error contiene información sensible.
        """
        error_str = str(error).lower()
        
        # Lista de palabras que indican información sensible
        sensitive_keywords = [
            'uuid', 'id', 'traceback', 'stack', 'exception', 'error',
            'database', 'sql', 'query', 'connection', 'timeout',
            'file', 'path', 'directory', 'permission', 'access',
            'password', 'token', 'secret', 'key', 'credential'
        ]
        
        # Si el error contiene información sensible, retornar mensaje genérico
        for keyword in sensitive_keywords:
            if keyword in error_str:
                return UserFriendlyError.GENERIC_ERROR
        
        return str(error)
    
    @staticmethod
    def get_friendly_message(error_type: str, context: Optional[dict] = None) -> str:
        """
        Obtiene un mensaje amigable basado en el tipo de error.
        
        Args:
            error_type: Tipo de error (ej: 'product_not_found', 'insufficient_points')
            context: Contexto adicional para personalizar el mensaje
        """
        messages = {
            'generic': UserFriendlyError.GENERIC_ERROR,
            'server_error': UserFriendlyError.SERVER_ERROR,
            'validation_error': UserFriendlyError.VALIDATION_ERROR,
            'not_found': UserFriendlyError.NOT_FOUND,
            'unauthorized': UserFriendlyError.UNAUTHORIZED,
            'forbidden': UserFriendlyError.FORBIDDEN,
            'invalid_credentials': UserFriendlyError.INVALID_CREDENTIALS,
            'account_inactive': UserFriendlyError.ACCOUNT_INACTIVE,
            'account_not_verified': UserFriendlyError.ACCOUNT_NOT_VERIFIED,
            'session_expired': UserFriendlyError.SESSION_EXPIRED,
            'email_exists': UserFriendlyError.EMAIL_ALREADY_EXISTS,
            'phone_exists': UserFriendlyError.PHONE_ALREADY_EXISTS,
            'weak_password': UserFriendlyError.WEAK_PASSWORD,
            'invalid_email': UserFriendlyError.INVALID_EMAIL,
            'invalid_phone': UserFriendlyError.INVALID_PHONE,
            'order_empty': UserFriendlyError.ORDER_EMPTY,
            'product_not_found': UserFriendlyError.PRODUCT_NOT_FOUND,
            'product_unavailable': UserFriendlyError.PRODUCT_UNAVAILABLE,
            'insufficient_stock': UserFriendlyError.INSUFFICIENT_STOCK,
            'insufficient_points': UserFriendlyError.INSUFFICIENT_POINTS,
            'order_not_found': UserFriendlyError.ORDER_NOT_FOUND,
            'order_cannot_cancel': UserFriendlyError.ORDER_CANNOT_CANCEL,
            'invalid_order_status': UserFriendlyError.INVALID_ORDER_STATUS,
            'qr_not_found': UserFriendlyError.QR_NOT_FOUND,
            'qr_already_used': UserFriendlyError.QR_ALREADY_USED,
            'qr_expired': UserFriendlyError.QR_EXPIRED,
            'qr_inactive': UserFriendlyError.QR_INACTIVE,
            'qr_limit_reached': UserFriendlyError.QR_LIMIT_REACHED,
            'invalid_qr_format': UserFriendlyError.INVALID_QR_FORMAT,
            'points_error': UserFriendlyError.POINTS_ERROR,
            'insufficient_balance': UserFriendlyError.INSUFFICIENT_BALANCE,
            'profile_update_error': UserFriendlyError.PROFILE_UPDATE_ERROR,
            'password_change_error': UserFriendlyError.PASSWORD_CHANGE_ERROR,
            'password_mismatch': UserFriendlyError.PASSWORD_MISMATCH,
            'password_same': UserFriendlyError.PASSWORD_SAME,
            'invalid_image_type': UserFriendlyError.INVALID_IMAGE_TYPE,
            'image_too_large': UserFriendlyError.IMAGE_TOO_LARGE,
            'image_upload_error': UserFriendlyError.IMAGE_UPLOAD_ERROR,
            'image_delete_error': UserFriendlyError.IMAGE_DELETE_ERROR,
            'otp_invalid': UserFriendlyError.OTP_INVALID,
            'otp_expired': UserFriendlyError.OTP_EXPIRED,
            'otp_not_sent': UserFriendlyError.OTP_NOT_SENT,
            'pqrs_create_error': UserFriendlyError.PQRS_CREATE_ERROR,
            'pqrs_not_found': UserFriendlyError.PQRS_NOT_FOUND,
        }
        
        message = messages.get(error_type, UserFriendlyError.GENERIC_ERROR)
        
        # Personalizar mensaje con contexto si está disponible
        if context:
            if 'product_name' in context and 'insufficient_stock' in error_type:
                return f"No hay suficiente stock disponible para '{context['product_name']}'."
            if 'points_needed' in context and 'insufficient_points' in error_type:
                return f"No tienes suficientes puntos. Necesitas {context['points_needed']} puntos."
            if 'points_available' in context and 'insufficient_points' in error_type:
                return f"No tienes suficientes puntos. Tienes {context['points_available']} puntos disponibles."
        
        return message

