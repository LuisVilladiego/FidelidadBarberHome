from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ValidationError as PydanticValidationError
import uvicorn
import logging
from contextlib import asynccontextmanager
from typing import Dict, Optional
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings
from app.core.database import engine, SessionLocal
from app.core.redis_client import redis_client, init_redis, get_redis
from app.api.v1.api import api_router
from app.core.exceptions import BarberHomeException
from app.services.qr_cleanup_service import cleanup_expired_qr_codes
from sqlalchemy import text

# Configurar logging PRIMERO
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Importar scheduler de forma opcional
try:
    from apscheduler.schedulers.asyncio import AsyncIOScheduler
    from apscheduler.triggers.cron import CronTrigger
    SCHEDULER_AVAILABLE = True
except ImportError:
    SCHEDULER_AVAILABLE = False
    logger.warning("⚠️  APScheduler no disponible. Las tareas programadas no funcionarán.")

# Scheduler para tareas programadas (opcional)
scheduler = None
if SCHEDULER_AVAILABLE:
    try:
        # Configurar con daemon=True para que no bloquee el servidor
        scheduler = AsyncIOScheduler(daemon=True)
    except Exception as e:
        logger.warning(f"⚠️  No se pudo inicializar el scheduler: {e}")
        scheduler = None


# Modelos para respuestas de la API
class ServiceStatus(BaseModel):
    """Modelo para el estado de un servicio"""
    redis: str
    postgresql: str


class HealthResponse(BaseModel):
    """Modelo para la respuesta del health check"""
    status: str
    services: ServiceStatus
    version: str


class HealthErrorResponse(BaseModel):
    """Modelo para respuesta de error del health check"""
    status: str
    error: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación"""
    # Startup
    logger.info("🚀 Iniciando BarberHome API")
    
    # Inicializar Redis (opcional)
    try:
        await init_redis()
    except Exception as e:
        logger.warning(f"⚠️  Redis no disponible: {e}. El sistema continuará sin cache.")
    
    # Verificar conexión a PostgreSQL (requerido)
    postgres_connected = False
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        logger.info("✅ PostgreSQL conectado correctamente")
        postgres_connected = True
    except Exception as e:
        logger.error("")
        logger.error("=" * 70)
        logger.error("❌ ERROR: PostgreSQL no está disponible")
        logger.error("=" * 70)
        logger.error(f"Detalle: {e}")
        logger.error("")
        logger.error("📋 PARA SOLUCIONAR ESTE PROBLEMA:")
        logger.error("")
        logger.error("   1. Abre Docker Desktop desde el menú de Windows")
        logger.error("   2. Espera a que Docker Desktop esté completamente iniciado")
        logger.error("      (deberías ver el icono en la bandeja del sistema)")
        logger.error("")
        logger.error("   3. Abre una NUEVA terminal PowerShell y ejecuta:")
        logger.error("      cd C:\\xampp\\htdocs\\SoftwareWebBarberHome")
        logger.error("      docker-compose -f docker-compose-simple.yml up -d")
        logger.error("")
        logger.error("   4. Verifica que los contenedores estén ejecutándose:")
        logger.error("      docker ps")
        logger.error("")
        logger.error("   Deberías ver: barberhome_postgres y barberhome_redis")
        logger.error("")
        logger.error("=" * 70)
        logger.warning("⚠️  El servidor continuará ejecutándose pero NO funcionará hasta que")
        logger.warning("    PostgreSQL esté disponible. Algunas funcionalidades estarán limitadas.")
        logger.error("")
    
    # Iniciar scheduler para tareas programadas (solo si está disponible)
    # Usar la variable global scheduler
    global scheduler
    if postgres_connected and scheduler is not None:
        try:
            # Programar limpieza de códigos QR desactivados todos los días a las 2:00 AM
            def run_cleanup():
                """Wrapper para ejecutar la limpieza"""
                try:
                    stats = cleanup_expired_qr_codes()
                    logger.info(f"Limpieza automática completada: {stats}")
                except Exception as e:
                    logger.error(f"Error en limpieza automática: {e}", exc_info=True)
            
            scheduler.add_job(
                run_cleanup,
                trigger=CronTrigger(hour=2, minute=0),  # Ejecutar diariamente a las 2:00 AM
                id='cleanup_expired_qr_codes',
                name='Limpieza automática de códigos QR desactivados',
                replace_existing=True
            )
            scheduler.start()
            logger.info("✅ Scheduler de tareas programadas iniciado")
            logger.info("   - Limpieza de códigos QR: Diariamente a las 2:00 AM")
        except Exception as e:
            logger.error(f"⚠️  Error iniciando scheduler: {e}", exc_info=True)
            # Continuar aunque falle el scheduler, no es crítico
            scheduler = None
    
    yield
    
    # Shutdown
    logger.info("🛑 Cerrando BarberHome API")
    
    # Detener scheduler
    if scheduler is not None and scheduler.running:
        try:
            scheduler.shutdown()
            logger.info("✅ Scheduler detenido")
        except Exception as e:
            logger.warning(f"Error deteniendo scheduler: {e}")


# Crear aplicación FastAPI
app = FastAPI(
    title="BarberHome API",
    description="API para sistema de fidelización y marketplace de BarberHome",
    version="1.0.0",
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
    lifespan=lifespan
)

# Configurar CORS - DEBE estar antes de TrustedHostMiddleware
# En desarrollo, permitir orígenes específicos del frontend
if settings.ENVIRONMENT == "development":
    cors_origins = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]
else:
    # En producción, usar orígenes específicos (no permitir "*")
    cors_origins = [origin for origin in settings.ALLOWED_HOSTS if origin != "*"]
    if not cors_origins:
        logger.warning("⚠️  ADVERTENCIA: ALLOWED_HOSTS contiene '*' en producción. Esto es inseguro.")

# Headers permitidos - restringir en producción
allowed_headers = [
    "Content-Type",
    "Authorization",
    "Accept",
    "Origin",
    "X-Requested-With",
] if settings.ENVIRONMENT != "development" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=allowed_headers,
    expose_headers=["Content-Type", "Authorization"],
)

# Middleware de hosts confiables (deshabilitado en desarrollo para evitar conflictos con CORS)
if settings.ENVIRONMENT != "development":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.ALLOWED_HOSTS
    )


# Middleware para agregar headers de seguridad
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Middleware para agregar headers de seguridad HTTP"""
    
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        
        # Headers de seguridad
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Content Security Policy básico
        if settings.ENVIRONMENT == "production":
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: https:; "
                "font-src 'self' data:; "
                "connect-src 'self'"
            )
        
        # Prevenir cache de respuestas sensibles
        if request.url.path.startswith("/api/v1/auth/"):
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        
        return response

app.add_middleware(SecurityHeadersMiddleware)

# Rate limiting - aplicar rate limiting general
# En producción, considerar usar Redis para rate limiting distribuido
from app.middleware.rate_limit import RateLimitMiddleware
app.add_middleware(
    RateLimitMiddleware,
    calls=settings.RATE_LIMIT_PER_MINUTE,
    period=60
)


# Función auxiliar para obtener headers de CORS
def get_cors_headers(request: Request) -> dict:
    """Obtiene los headers de CORS apropiados para la petición"""
    origin = request.headers.get("origin")
    if not origin:
        return {}
    
    # En desarrollo, permitir los orígenes del frontend
    if settings.ENVIRONMENT == "development":
        allowed_origins = [
            "http://localhost:3000",
            "http://localhost:5173",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:5173",
        ]
        if origin in allowed_origins:
            return {
                "Access-Control-Allow-Origin": origin,
                "Access-Control-Allow-Credentials": "true",
                "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS, PATCH",
                "Access-Control-Allow-Headers": "*",
            }
    else:
        # En producción, verificar contra ALLOWED_HOSTS
        if origin in cors_origins:
            return {
                "Access-Control-Allow-Origin": origin,
                "Access-Control-Allow-Credentials": "true",
                "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS, PATCH",
                "Access-Control-Allow-Headers": "*",
            }
    
    return {}


# Manejador de excepciones personalizado
@app.exception_handler(BarberHomeException)
async def barber_home_exception_handler(request: Request, exc: BarberHomeException):
    """Maneja excepciones personalizadas de BarberHome"""
    headers = get_cors_headers(request)
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error_code,
            "message": exc.message,
            "details": exc.details
        },
        headers=headers
    )


# Manejador de excepciones global para errores 500
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Maneja todas las excepciones no capturadas y asegura que CORS funcione"""
    import traceback
    
    headers = get_cors_headers(request)
    
    # Log del error (siempre loguear detalles completos en el servidor)
    error_trace = traceback.format_exc()
    logger.error(f"Error no manejado en {request.url.path}: {str(exc)}")
    logger.error(f"Traceback completo:\n{error_trace}")
    
    # En producción, no exponer detalles del error al cliente
    # Solo mostrar mensaje genérico
    error_message = "Error interno del servidor"
    error_details = None
    
    if settings.DEBUG:
        # En desarrollo, mostrar más información
        error_message = f"Error interno del servidor: {str(exc)}"
        error_details = error_trace
    else:
        # En producción, solo loguear pero no exponer
        error_message = "Ha ocurrido un error inesperado. Por favor intenta más tarde."
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "internal_server_error",
            "message": error_message,
            "details": error_details
        },
        headers=headers
    )


# Manejador de errores de validación de Pydantic
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Maneja errores de validación de Pydantic y los formatea de manera amigable"""
    errors = exc.errors()
    
    # Extraer el primer error más relevante
    error_messages = []
    for error in errors:
        field = " -> ".join(str(loc) for loc in error.get("loc", []))
        msg = error.get("msg", "Error de validación")
        error_type = error.get("type", "")
        
        # Formatear mensajes más amigables
        if error_type == "value_error":
            # Extraer el mensaje del ValueError
            # Pydantic puede poner el mensaje en diferentes lugares
            error_msg = msg
            
            # Intentar extraer el mensaje del contexto
            if "ctx" in error and isinstance(error["ctx"], dict):
                ctx = error["ctx"]
                # Si hay un objeto ValueError, extraer su mensaje
                if "error" in ctx:
                    error_obj = ctx["error"]
                    if isinstance(error_obj, Exception):
                        error_msg = str(error_obj)
                    elif isinstance(error_obj, str):
                        error_msg = error_obj
                    else:
                        error_msg = str(error_obj)
                else:
                    # Buscar cualquier mensaje en el contexto
                    for key, value in ctx.items():
                        if isinstance(value, str) and len(value) > 10:
                            error_msg = value
                            break
                        elif isinstance(value, Exception):
                            error_msg = str(value)
                            break
            
            # Si el mensaje contiene información útil, usarlo
            if error_msg and error_msg != "Value error" and "Value error" not in error_msg:
                error_messages.append(error_msg)
            elif field and field != "body":
                error_messages.append(f"{field}: {msg}")
            else:
                error_messages.append(msg)
        elif field and field != "body":
            error_messages.append(f"{field}: {msg}")
        else:
            error_messages.append(msg)
    
    # Si hay múltiples errores, combinarlos
    detail = "; ".join(error_messages) if error_messages else "Error de validación"
    
    logger.error(f"Error de validación en {request.url.path}: {detail}")
    
    # Convertir los errores a un formato serializable
    serializable_errors = []
    for error in errors:
        serializable_error = {
            "loc": list(error.get("loc", [])),
            "msg": str(error.get("msg", "")),
            "type": str(error.get("type", ""))
        }
        # Solo incluir ctx si es serializable
        if "ctx" in error and isinstance(error["ctx"], dict):
            ctx = {}
            for key, value in error["ctx"].items():
                if isinstance(value, (str, int, float, bool, type(None))):
                    ctx[key] = value
                elif isinstance(value, Exception):
                    ctx[key] = str(value)
                else:
                    ctx[key] = str(value)
            if ctx:
                serializable_error["ctx"] = ctx
        serializable_errors.append(serializable_error)
    
    # Asegurar headers de CORS en respuestas de validación
    headers = get_cors_headers(request)
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": detail,
            "errors": serializable_errors
        },
        headers=headers
    )


# Health check endpoint
@app.get(
    "/health",
    response_model=HealthResponse,
    responses={
        503: {
            "model": HealthErrorResponse,
            "description": "Servicios no disponibles"
        }
    },
    summary="Health Check",
    description="Endpoint de verificación de salud del sistema",
    tags=["default"]
)
async def health_check():
    """
    Verifica el estado de salud de todos los servicios del sistema.
    
    Retorna el estado de Redis, PostgreSQL y la versión de la API.
    """
    try:
        # Verificar Redis
        try:
            client = get_redis()
            if client is None:
                logger.warning("Redis client is None")
                redis_status = "unhealthy"
            else:
                pong = await client.ping()
                if pong:
                    redis_status = "healthy"
                else:
                    redis_status = "unhealthy"
        except AttributeError as e:
            logger.error(f"Redis not initialized: {e}")
            redis_status = "unhealthy"
        except Exception as e:
            logger.error(f"Redis health check error: {e}")
            redis_status = "unhealthy"
        
        # Verificar PostgreSQL
        db = SessionLocal()
        try:
            db.execute(text("SELECT 1"))
            db_status = "healthy"
        except Exception:
            db_status = "unhealthy"
        finally:
            db.close()
        
        # El sistema es saludable si PostgreSQL está funcionando
        # Redis es opcional (se puede usar para cache pero no es crítico)
        overall_status = "healthy" if db_status == "healthy" else "unhealthy"
        
        return {
            "status": overall_status,
            "services": {
                "redis": redis_status,
                "postgresql": db_status
            },
            "version": "1.0.0"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "error": "El servicio no está disponible en este momento"
            }
        )


# Incluir rutas de la API
app.include_router(api_router, prefix="/api/v1")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development",
        log_level="info"
    )



