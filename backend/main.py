from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import logging
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import engine, SessionLocal
from app.core.redis_client import redis_client
from app.api.v1.api import api_router
from app.core.exceptions import BarberHomeException


# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación"""
    # Startup
    logger.info("🚀 Iniciando BarberHome API")
    
    # Verificar conexión a Redis
    try:
        await redis_client.ping()
        logger.info("✅ Redis conectado correctamente")
    except Exception as e:
        logger.error(f"❌ Error conectando a Redis: {e}")
    
    # Verificar conexión a PostgreSQL
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        logger.info("✅ PostgreSQL conectado correctamente")
    except Exception as e:
        logger.error(f"❌ Error conectando a PostgreSQL: {e}")
    
    yield
    
    # Shutdown
    logger.info("🛑 Cerrando BarberHome API")


# Crear aplicación FastAPI
app = FastAPI(
    title="BarberHome API",
    description="API para sistema de fidelización y marketplace de BarberHome",
    version="1.0.0",
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
    lifespan=lifespan
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware de hosts confiables
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS
)


# Manejador de excepciones personalizado
@app.exception_handler(BarberHomeException)
async def barber_home_exception_handler(request, exc: BarberHomeException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error_code,
            "message": exc.message,
            "details": exc.details
        }
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Endpoint de verificación de salud del sistema"""
    try:
        # Verificar Redis
        redis_status = "healthy" if await redis_client.ping() else "unhealthy"
        
        # Verificar PostgreSQL
        db = SessionLocal()
        try:
            db.execute("SELECT 1")
            db_status = "healthy"
        except Exception:
            db_status = "unhealthy"
        finally:
            db.close()
        
        return {
            "status": "healthy" if redis_status == "healthy" and db_status == "healthy" else "unhealthy",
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
                "error": str(e)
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



