import redis.asyncio as redis
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Cliente Redis global
redis_client: redis.Redis = None


async def init_redis():
    """Inicializar cliente Redis"""
    global redis_client
    try:
        redis_client = redis.from_url(
            settings.REDIS_URL,
            password=settings.REDIS_PASSWORD,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=True
        )
        await redis_client.ping()
        logger.info("✅ Redis conectado correctamente")
    except Exception as e:
        logger.warning(f"⚠️  Redis no disponible: {e}. Continuando sin cache.")
        redis_client = None


async def close_redis():
    """Cerrar conexión Redis"""
    global redis_client
    if redis_client:
        await redis_client.close()
        logger.info("🔌 Conexión Redis cerrada")


def get_redis():
    """Obtener cliente Redis"""
    return redis_client



