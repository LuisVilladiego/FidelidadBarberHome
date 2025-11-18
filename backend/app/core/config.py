from pydantic_settings import BaseSettings
from typing import List, Optional
import os
import secrets
from pathlib import Path


def generate_secret_key() -> str:
    """Generar una clave secreta aleatoria segura"""
    return secrets.token_urlsafe(32)


class Settings(BaseSettings):
    """Configuración de la aplicación"""
    
    # Información básica
    PROJECT_NAME: str = "BarberHome"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Sistema de fidelización y marketplace para BarberHome"
    
    # Entorno
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Base de datos - usar variables de entorno en producción
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://barberhome:barberhome123@localhost:5432/barberhome"
    )
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    REDIS_PASSWORD: Optional[str] = os.getenv("REDIS_PASSWORD")
    
    # JWT - SECRET_KEY debe ser proporcionada como variable de entorno en producción
    # Si no se proporciona, se genera una aleatoria (solo para desarrollo)
    SECRET_KEY: str = os.getenv("SECRET_KEY", generate_secret_key())
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS - en producción debe ser una lista específica de orígenes
    ALLOWED_HOSTS: List[str] = os.getenv(
        "ALLOWED_HOSTS",
        "*" if os.getenv("ENVIRONMENT") == "development" else ""
    ).split(",") if os.getenv("ALLOWED_HOSTS") else ["*"]
    
    # Twilio (SMS) - usar variables de entorno
    TWILIO_ACCOUNT_SID: Optional[str] = os.getenv("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN: Optional[str] = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_PHONE_NUMBER: Optional[str] = os.getenv("TWILIO_PHONE_NUMBER")
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # QR Codes
    QR_CODE_EXPIRY_HOURS: int = 24
    
    # Points System
    DEFAULT_POINTS_PER_SERVICE: int = 10
    BONUS_POINTS_MULTIPLIER: float = 1.5
    
    # File Upload
    MAX_FILE_SIZE: int = 5 * 1024 * 1024  # 5MB
    ALLOWED_FILE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    
    # Email (opcional) - usar variables de entorno
    SMTP_HOST: Optional[str] = os.getenv("SMTP_HOST")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME: Optional[str] = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD")
    SMTP_TLS: bool = os.getenv("SMTP_TLS", "true").lower() == "true"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Crear instancia global de configuración
settings = Settings()


# Configuración específica por entorno
if settings.ENVIRONMENT == "production":
    settings.DEBUG = False
    settings.LOG_LEVEL = "WARNING"
    settings.ALLOWED_HOSTS = ["barberhome.com", "www.barberhome.com"]
elif settings.ENVIRONMENT == "staging":
    settings.DEBUG = False
    settings.LOG_LEVEL = "INFO"
    settings.ALLOWED_HOSTS = ["staging.barberhome.com"]
else:  # development
    settings.DEBUG = True
    settings.LOG_LEVEL = "DEBUG"
    settings.ALLOWED_HOSTS = ["*"]



