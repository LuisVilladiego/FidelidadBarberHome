"""Validador de números de teléfono para BarberHome"""
import re
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class PhoneValidationError(Exception):
    """Excepción para errores de validación de teléfono"""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class PhoneValidator:
    """Validador de números de teléfono"""
    
    # Patrones comunes de números de teléfono
    # Formato E.164: +[código país][número] (ej: +573001234567)
    E164_PATTERN = re.compile(r'^\+[1-9]\d{1,14}$')
    
    # Patrones para números colombianos comunes
    COLOMBIAN_PATTERNS = [
        re.compile(r'^\+57\d{10}$'),  # +57 seguido de 10 dígitos
        re.compile(r'^57\d{10}$'),    # 57 seguido de 10 dígitos (sin +)
        re.compile(r'^0\d{10}$'),     # 0 seguido de 10 dígitos (formato local)
        re.compile(r'^\d{10}$'),      # 10 dígitos (formato local sin 0)
    ]
    
    @staticmethod
    def normalize_phone(phone: str) -> str:
        """
        Normaliza un número de teléfono al formato E.164 estándar
        Formato E.164: +[código país][número sin ceros iniciales]
        """
        if not phone:
            raise PhoneValidationError("El número de teléfono no puede estar vacío")
        
        # Eliminar espacios, guiones, paréntesis y otros caracteres
        cleaned = re.sub(r'[\s\-\(\)\.]', '', phone.strip())
        
        # Si ya está en formato E.164, validar y retornar
        if PhoneValidator.E164_PATTERN.match(cleaned):
            return cleaned
        
        # Normalizar números colombianos (código país 57)
        if cleaned.startswith('57') and len(cleaned) == 12:
            # +57 seguido de 10 dígitos
            return f"+{cleaned}"
        elif cleaned.startswith('0') and len(cleaned) == 11:
            # 0 seguido de 10 dígitos -> convertir a +57
            return f"+57{cleaned[1:]}"
        elif len(cleaned) == 10 and cleaned.isdigit():
            # 10 dígitos -> asumir Colombia y agregar +57
            return f"+57{cleaned}"
        elif cleaned.startswith('+57') and len(cleaned) == 13:
            # Ya tiene +57 y 10 dígitos
            return cleaned
        
        # Si no coincide con ningún patrón, intentar agregar + si no lo tiene
        if not cleaned.startswith('+'):
            # Intentar agregar código de país (asumir Colombia por defecto)
            if len(cleaned) == 10 and cleaned.isdigit():
                return f"+57{cleaned}"
            elif len(cleaned) == 11 and cleaned.startswith('0') and cleaned[1:].isdigit():
                return f"+57{cleaned[1:]}"
        
        # Si no se puede normalizar, lanzar error
        raise PhoneValidationError(
            f"El número de teléfono que ingresaste no es válido. "
            f"Por favor ingresa un número de 10 dígitos (ej: 3001234567) o con código de país (ej: +573001234567)."
        )
    
    @staticmethod
    def validate_phone(phone: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Valida y normaliza un número de teléfono
        Retorna: (es_válido, número_normalizado, mensaje_error)
        """
        try:
            normalized = PhoneValidator.normalize_phone(phone)
            
            # Validar formato E.164 final
            if not PhoneValidator.E164_PATTERN.match(normalized):
                return False, None, "El formato del número de teléfono no es válido. Por favor ingresa un número de 10 dígitos (ej: 3001234567) o con código de país (ej: +573001234567)."
            
            # Validar longitud (E.164 permite hasta 15 dígitos después del +)
            if len(normalized) < 8 or len(normalized) > 16:
                return False, None, "El número de teléfono debe tener entre 8 y 15 dígitos. Por favor verifica que hayas ingresado el número correctamente."
            
            return True, normalized, None
            
        except PhoneValidationError as e:
            return False, None, e.message
        except Exception as e:
            logger.error(f"Error validando teléfono: {e}")
            return False, None, f"Error validando el número de teléfono: {str(e)}"
    
    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        """Verifica si un número de teléfono es válido"""
        is_valid, _, _ = PhoneValidator.validate_phone(phone)
        return is_valid
    
    @staticmethod
    def format_phone_for_display(phone: str) -> str:
        """Formatea un número de teléfono para mostrar (formato amigable)"""
        try:
            normalized = PhoneValidator.normalize_phone(phone)
            # Formatear: +57 300 123 4567
            if normalized.startswith('+57') and len(normalized) == 13:
                number = normalized[3:]
                return f"+57 {number[:3]} {number[3:6]} {number[6:]}"
            return normalized
        except:
            return phone

