"""
Validador de contraseñas basado en las recomendaciones de Google para seguridad.
Implementa los siguientes criterios:
1. Combinación de caracteres: mayúsculas, minúsculas, números y símbolos
2. Longitud: entre 8 y 100 caracteres
3. Evitar contraseñas comunes
4. No usar información personal
5. Evitar acentos o espacios al inicio/final
"""
import re
from typing import Optional, List, Tuple
import logging

logger = logging.getLogger(__name__)

# Lista de contraseñas comunes (las 100 más usadas)
COMMON_PASSWORDS = {
    "password", "12345678", "123456789", "1234567890", "qwerty", "abc123",
    "password123", "123456", "password1", "1234567", "welcome", "12345",
    "admin123", "123123", "root", "letmein", "passw0rd", "Password1",
    "password1234", "111111", "monkey", "1234", "qwerty123", "dragon",
    "master", "hello123", "123qwe", "iloveyou", "welcome123", "sunshine",
    "princess", "football", "welcome1", "admin", "12345678910", "shadow",
    "superman", "qazwsx", "michael", "login", "buster", "jesus", "ninja",
    "mustang", "password12", "baseball", "batman", "trustno1", "thomas",
    "tigger", "soccer", "anthony", "password2", "harley", "hockey", "ranger",
    "daniel", "hunter", "fuckme", "hannah", "michelle", "guitar", "rockyou",
    "jessica", "charlie", "jordan", "freedom", "whatever", "summer", "jennifer",
    "computer", "pepper", "cookie", "matthew", "access", "joshua", "qwertyuiop",
    "qwerty12", "zaq1zaq1", "zaq12wsx", "1qaz2wsx", "1234qwer", "qwer1234"
}


class PasswordValidationError(Exception):
    """Excepción para errores de validación de contraseña"""
    def __init__(self, message: str, errors: Optional[List[str]] = None):
        self.message = message
        self.errors = errors or []
        super().__init__(self.message)


class PasswordValidator:
    """Validador de contraseñas con criterios de seguridad de Google"""
    
    MIN_LENGTH = 8
    MAX_LENGTH = 100
    
    @staticmethod
    def validate_password(
        password: str,
        user_data: Optional[dict] = None
    ) -> Tuple[bool, List[str]]:
        """
        Valida una contraseña según los criterios de Google.
        
        Args:
            password: La contraseña a validar
            user_data: Diccionario opcional con información del usuario 
                      (first_name, last_name, email, phone) para verificar
                      que no se use información personal
        
        Returns:
            Tuple[bool, List[str]]: (es_válida, lista_de_errores)
        """
        errors = []
        
        # 1. Validar longitud (8-100 caracteres)
        if len(password) < PasswordValidator.MIN_LENGTH:
            errors.append(
                f"Tu contraseña es muy corta. Debe tener al menos {PasswordValidator.MIN_LENGTH} caracteres para mayor seguridad."
            )
        elif len(password) > PasswordValidator.MAX_LENGTH:
            errors.append(
                f"Tu contraseña es muy larga. Debe tener máximo {PasswordValidator.MAX_LENGTH} caracteres."
            )
        
        # 2. Validar espacios al inicio o final
        if password.startswith(" ") or password.endswith(" "):
            errors.append(
                "Tu contraseña no puede comenzar o terminar con espacios. Por favor, elimina los espacios al inicio o final."
            )
        
        # 3. Validar caracteres con acentos (ñ, á, é, í, ó, ú, etc.)
        if re.search(r'[ñáéíóúüÑÁÉÍÓÚÜâêîôûÂÊÎÔÛàèìòùÀÈÌÒÙäëïöüÄËÏÖÜ]', password):
            errors.append(
                "Tu contraseña no puede contener letras con acentos (ñ, á, é, í, ó, ú, etc.). Usa solo letras sin acentos."
            )
        
        # 4. Validar combinación de caracteres
        has_uppercase = re.search(r'[A-Z]', password)
        has_lowercase = re.search(r'[a-z]', password)
        has_digit = re.search(r'\d', password)
        has_special = re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>/?~`]', password)
        
        missing_chars = []
        if not has_uppercase:
            missing_chars.append("al menos una letra mayúscula")
        if not has_lowercase:
            missing_chars.append("al menos una letra minúscula")
        if not has_digit:
            missing_chars.append("al menos un número")
        if not has_special:
            missing_chars.append("al menos un símbolo especial (!@#$%^&*)")
        
        if missing_chars:
            errors.append(
                f"Tu contraseña debe incluir {', '.join(missing_chars)} para mayor seguridad."
            )
        
        # 5. Validar contraseñas comunes
        password_lower = password.lower().strip()
        if password_lower in COMMON_PASSWORDS:
            errors.append(
                "Esta contraseña es muy común y fácil de adivinar. Por favor, elige una más segura"
            )
        
        # 6. Validar información personal (si se proporciona)
        if user_data:
            personal_info_errors = PasswordValidator._check_personal_info(
                password, user_data
            )
            errors.extend(personal_info_errors)
        
        # 7. Validar patrones repetitivos (como "aaaa" o "1234")
        if PasswordValidator._has_repetitive_pattern(password):
            errors.append(
                "La contraseña contiene patrones repetitivos. Elige una contraseña más única"
            )
        
        # 8. Validar secuencias comunes (como "qwerty" o "abcd")
        if PasswordValidator._has_common_sequence(password):
            errors.append(
                "La contraseña contiene secuencias de teclado comunes. Elige una contraseña más única"
            )
        
        return len(errors) == 0, errors
    
    @staticmethod
    def _check_personal_info(password: str, user_data: dict) -> List[str]:
        """Verifica si la contraseña contiene información personal"""
        errors = []
        password_lower = password.lower()
        
        # Verificar nombre
        if user_data.get("first_name"):
            first_name_lower = user_data["first_name"].lower()
            if len(first_name_lower) >= 3 and first_name_lower in password_lower:
                errors.append(
                    "Por seguridad, tu contraseña no debe contener tu nombre. Elige una contraseña diferente."
                )
        
        # Verificar apellido
        if user_data.get("last_name"):
            last_name_lower = user_data["last_name"].lower()
            if len(last_name_lower) >= 3 and last_name_lower in password_lower:
                errors.append(
                    "Por seguridad, tu contraseña no debe contener tu apellido. Elige una contraseña diferente."
                )
        
        # Verificar email (parte antes del @)
        if user_data.get("email"):
            email_parts = user_data["email"].split("@")[0].lower()
            if len(email_parts) >= 3 and email_parts in password_lower:
                errors.append(
                    "Por seguridad, tu contraseña no debe contener tu correo electrónico. Elige una contraseña diferente."
                )
        
        # Verificar teléfono (últimos 4 dígitos)
        if user_data.get("phone"):
            phone_clean = re.sub(r'\D', '', user_data["phone"])
            if len(phone_clean) >= 4:
                last_four = phone_clean[-4:]
                if last_four in password:
                    errors.append(
                        "Por seguridad, tu contraseña no debe contener tu número de teléfono. Elige una contraseña diferente."
                    )
        
        return errors
    
    @staticmethod
    def _has_repetitive_pattern(password: str) -> bool:
        """Verifica si la contraseña tiene patrones repetitivos"""
        # Verificar repetición de caracteres (más de 3 veces seguidas)
        if re.search(r'(.)\1{3,}', password):
            return True
        
        # Verificar patrones como "ababab" o "123123"
        for i in range(len(password) - 5):
            pattern = password[i:i+3]
            if password[i+3:i+6] == pattern:
                return True
        
        return False
    
    @staticmethod
    def _has_common_sequence(password: str) -> bool:
        """Verifica si la contraseña contiene secuencias comunes del teclado"""
        password_lower = password.lower()
        
        # Secuencias de teclado comunes
        sequences = [
            "qwerty", "asdf", "zxcv", "123456", "654321",
            "abcdef", "abcdefg", "abcd", "abc123"
        ]
        
        for seq in sequences:
            if seq in password_lower:
                return True
        
        return False
    
    @staticmethod
    def validate_password_strength(password: str) -> dict:
        """
        Evalúa la fortaleza de una contraseña y retorna un análisis detallado.
        
        Returns:
            dict: Información sobre la fortaleza de la contraseña
        """
        is_valid, errors = PasswordValidator.validate_password(password)
        
        strength = "débil"
        score = 0
        
        # Calcular score de fortaleza
        if len(password) >= 12:
            score += 2
        elif len(password) >= 8:
            score += 1
        
        if re.search(r'[A-Z]', password):
            score += 1
        if re.search(r'[a-z]', password):
            score += 1
        if re.search(r'\d', password):
            score += 1
        if re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>/?~`]', password):
            score += 1
        if len(password) >= 16:
            score += 1
        
        # Determinar fortaleza
        if score >= 6:
            strength = "muy fuerte"
        elif score >= 4:
            strength = "fuerte"
        elif score >= 3:
            strength = "media"
        else:
            strength = "débil"
        
        return {
            "is_valid": is_valid,
            "errors": errors,
            "strength": strength,
            "score": score,
            "max_score": 7,
            "requirements": {
                "length": f"{len(password)}/{PasswordValidator.MIN_LENGTH}-{PasswordValidator.MAX_LENGTH}",
                "has_uppercase": bool(re.search(r'[A-Z]', password)),
                "has_lowercase": bool(re.search(r'[a-z]', password)),
                "has_digit": bool(re.search(r'\d', password)),
                "has_special": bool(re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>/?~`]', password)),
            }
        }


def validate_password_for_user(
    password: str,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    email: Optional[str] = None,
    phone: Optional[str] = None
) -> None:
    """
    Valida una contraseña para un usuario específico.
    Lanza PasswordValidationError si la contraseña no cumple los criterios.
    """
    user_data = {}
    if first_name:
        user_data["first_name"] = first_name
    if last_name:
        user_data["last_name"] = last_name
    if email:
        user_data["email"] = email
    if phone:
        user_data["phone"] = phone
    
    is_valid, errors = PasswordValidator.validate_password(password, user_data)
    
    if not is_valid:
        raise PasswordValidationError(
            "La contraseña no cumple con los criterios de seguridad requeridos",
            errors
        )



