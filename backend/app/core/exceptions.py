from fastapi import HTTPException, status


class BarberHomeException(Exception):
    """Excepción base para BarberHome"""
    
    def __init__(
        self,
        message: str,
        error_code: str = "BARBER_HOME_ERROR",
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: dict = None
    ):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(BarberHomeException):
    """Error de validación"""
    
    def __init__(self, message: str, details: dict = None):
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


class AuthenticationError(BarberHomeException):
    """Error de autenticación"""
    
    def __init__(self, message: str = "Credenciales inválidas"):
        super().__init__(
            message=message,
            error_code="AUTHENTICATION_ERROR",
            status_code=status.HTTP_401_UNAUTHORIZED
        )


class AuthorizationError(BarberHomeException):
    """Error de autorización"""
    
    def __init__(self, message: str = "No tienes permisos para realizar esta acción"):
        super().__init__(
            message=message,
            error_code="AUTHORIZATION_ERROR",
            status_code=status.HTTP_403_FORBIDDEN
        )


class NotFoundError(BarberHomeException):
    """Error de recurso no encontrado"""
    
    def __init__(self, message: str = "Recurso no encontrado"):
        super().__init__(
            message=message,
            error_code="NOT_FOUND_ERROR",
            status_code=status.HTTP_404_NOT_FOUND
        )


class ConflictError(BarberHomeException):
    """Error de conflicto"""
    
    def __init__(self, message: str = "Conflicto con el estado actual"):
        super().__init__(
            message=message,
            error_code="CONFLICT_ERROR",
            status_code=status.HTTP_409_CONFLICT
        )


class RateLimitError(BarberHomeException):
    """Error de límite de velocidad"""
    
    def __init__(self, message: str = "Demasiadas solicitudes"):
        super().__init__(
            message=message,
            error_code="RATE_LIMIT_ERROR",
            status_code=status.HTTP_429_TOO_MANY_REQUESTS
        )


class QRCodeError(BarberHomeException):
    """Error relacionado con códigos QR"""
    
    def __init__(self, message: str = "Error con código QR"):
        super().__init__(
            message=message,
            error_code="QR_CODE_ERROR",
            status_code=status.HTTP_400_BAD_REQUEST
        )


class PointsError(BarberHomeException):
    """Error relacionado con puntos"""
    
    def __init__(self, message: str = "Error con sistema de puntos"):
        super().__init__(
            message=message,
            error_code="POINTS_ERROR",
            status_code=status.HTTP_400_BAD_REQUEST
        )


class SMSError(BarberHomeException):
    """Error relacionado con SMS"""
    
    def __init__(self, message: str = "Error enviando SMS"):
        super().__init__(
            message=message,
            error_code="SMS_ERROR",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class EmailError(BarberHomeException):
    """Error relacionado con email"""
    
    def __init__(self, message: str = "Error enviando email"):
        super().__init__(
            message=message,
            error_code="EMAIL_ERROR",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )



