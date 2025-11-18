"""Middleware para rate limiting"""
import time
import logging
from typing import Dict, Tuple
from collections import defaultdict
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware simple de rate limiting basado en memoria
    En producción, debería usarse Redis para rate limiting distribuido
    """
    
    def __init__(self, app, calls: int = 60, period: int = 60):
        """
        Args:
            app: Aplicación FastAPI
            calls: Número de llamadas permitidas
            period: Período en segundos
        """
        super().__init__(app)
        self.calls = calls
        self.period = period
        # Almacenar timestamps de requests por IP
        # En producción, usar Redis
        self.requests: Dict[str, list] = defaultdict(list)
        self.last_cleanup = time.time()
        self.cleanup_interval = 300  # Limpiar cada 5 minutos
    
    def _get_client_ip(self, request: Request) -> str:
        """Obtener IP del cliente"""
        # Verificar headers de proxy
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # Tomar la primera IP (cliente original)
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        if request.client:
            return request.client.host
        
        return "unknown"
    
    def _cleanup_old_requests(self):
        """Limpiar requests antiguos para liberar memoria"""
        current_time = time.time()
        if current_time - self.last_cleanup < self.cleanup_interval:
            return
        
        cutoff_time = current_time - self.period
        for ip in list(self.requests.keys()):
            # Mantener solo requests dentro del período
            self.requests[ip] = [
                timestamp for timestamp in self.requests[ip]
                if timestamp > cutoff_time
            ]
            # Eliminar IPs sin requests
            if not self.requests[ip]:
                del self.requests[ip]
        
        self.last_cleanup = current_time
    
    def _is_rate_limited(self, ip: str) -> Tuple[bool, int]:
        """
        Verificar si la IP está rate limited
        
        Returns:
            Tuple[bool, int]: (is_limited, remaining_requests)
        """
        current_time = time.time()
        cutoff_time = current_time - self.period
        
        # Limpiar requests antiguos
        self.requests[ip] = [
            timestamp for timestamp in self.requests[ip]
            if timestamp > cutoff_time
        ]
        
        # Agregar request actual
        self.requests[ip].append(current_time)
        
        # Verificar límite
        request_count = len(self.requests[ip])
        remaining = max(0, self.calls - request_count)
        is_limited = request_count > self.calls
        
        return is_limited, remaining
    
    async def dispatch(self, request: Request, call_next):
        # Limpiar requests antiguos periódicamente
        self._cleanup_old_requests()
        
        # Obtener IP del cliente
        client_ip = self._get_client_ip(request)
        
        # Verificar rate limit
        is_limited, remaining = self._is_rate_limited(client_ip)
        
        if is_limited:
            logger.warning(f"Rate limit excedido para IP: {client_ip}, ruta: {request.url.path}")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Demasiadas solicitudes. Intenta nuevamente más tarde.",
                headers={
                    "X-RateLimit-Limit": str(self.calls),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(int(time.time()) + self.period),
                    "Retry-After": str(self.period)
                }
            )
        
        # Continuar con la request
        response = await call_next(request)
        
        # Agregar headers de rate limit
        response.headers["X-RateLimit-Limit"] = str(self.calls)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(int(time.time()) + self.period)
        
        return response


# Rate limiters específicos por ruta
class LoginRateLimitMiddleware(RateLimitMiddleware):
    """Rate limiter más estricto para endpoints de login"""
    def __init__(self, app):
        super().__init__(app, calls=5, period=60)  # 5 requests por minuto


class OTPRateLimitMiddleware(RateLimitMiddleware):
    """Rate limiter para endpoints de OTP"""
    def __init__(self, app):
        super().__init__(app, calls=3, period=60)  # 3 requests por minuto

