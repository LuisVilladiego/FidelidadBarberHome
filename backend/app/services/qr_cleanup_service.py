"""
Servicio para limpieza automática de códigos QR desactivados
Elimina códigos QR que han estado desactivados por más de 8 días hábiles
"""
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime, timedelta, timezone
from typing import List
import logging

from app.core.database import SessionLocal
from app.models import QRCode, QRCodeStatus

logger = logging.getLogger(__name__)


def is_business_day(date: datetime) -> bool:
    """Verifica si una fecha es un día hábil (lunes a viernes)"""
    # weekday() retorna 0 (lunes) a 6 (domingo)
    return date.weekday() < 5  # 0-4 son lunes a viernes


def add_business_days(start_date: datetime, business_days: int) -> datetime:
    """
    Agrega días hábiles a una fecha
    
    Args:
        start_date: Fecha inicial
        business_days: Número de días hábiles a agregar
    
    Returns:
        Fecha resultante después de agregar los días hábiles
    """
    current_date = start_date
    days_added = 0
    
    while days_added < business_days:
        current_date += timedelta(days=1)
        if is_business_day(current_date):
            days_added += 1
    
    return current_date


def count_business_days(start_date: datetime, end_date: datetime) -> int:
    """
    Cuenta los días hábiles entre dos fechas
    
    Args:
        start_date: Fecha inicial
        end_date: Fecha final
    
    Returns:
        Número de días hábiles entre las fechas
    """
    if end_date < start_date:
        return 0
    
    current_date = start_date
    business_days = 0
    
    while current_date <= end_date:
        if is_business_day(current_date):
            business_days += 1
        current_date += timedelta(days=1)
    
    return business_days


def get_deactivation_date(qr_code: QRCode) -> datetime:
    """
    Obtiene la fecha de desactivación de un código QR
    
    Si tiene deactivated_at, usa esa fecha.
    Si no, usa used_at si está USED.
    Si no, usa expires_at si está EXPIRED.
    Si no, usa used_at si existe.
    Si no, usa created_at como fallback.
    """
    # Prioridad 1: deactivated_at (si existe el campo)
    if hasattr(qr_code, 'deactivated_at') and qr_code.deactivated_at:
        return qr_code.deactivated_at
    
    # Prioridad 2: used_at si está USED
    if qr_code.status == QRCodeStatus.USED and qr_code.used_at:
        return qr_code.used_at
    
    # Prioridad 3: expires_at si está EXPIRED
    if qr_code.status == QRCodeStatus.EXPIRED:
        if qr_code.expires_at:
            return qr_code.expires_at
        # Si está expirado pero no tiene expires_at, usar used_at si existe
        if qr_code.used_at:
            return qr_code.used_at
    
    # Prioridad 4: used_at si existe (para códigos que fueron usados pero no tienen estado USED)
    if qr_code.used_at:
        return qr_code.used_at
    
    # Fallback: usar created_at
    return qr_code.created_at


def cleanup_expired_qr_codes(db: Session = None) -> dict:
    """
    Elimina códigos QR que han estado desactivados por más de 8 días hábiles
    
    Args:
        db: Sesión de base de datos (opcional, se crea una nueva si no se proporciona)
    
    Returns:
        Diccionario con estadísticas de la limpieza
    """
    should_close_db = False
    if db is None:
        db = SessionLocal()
        should_close_db = True
    
    try:
        # Asegurar que la sesión esté activa
        db.execute(text("SELECT 1"))
        now = datetime.now(timezone.utc)
        cutoff_date = add_business_days(now, -8)  # 8 días hábiles atrás
        
        # Buscar códigos QR desactivados (USED o EXPIRED)
        deactivated_qr_codes = db.query(QRCode).filter(
            QRCode.status.in_([QRCodeStatus.USED, QRCodeStatus.EXPIRED])
        ).all()
        
        qr_codes_to_delete = []
        stats = {
            'checked': len(deactivated_qr_codes),
            'deleted': 0,
            'kept': 0,
            'errors': 0
        }
        
        for qr_code in deactivated_qr_codes:
            try:
                deactivation_date = get_deactivation_date(qr_code)
                
                # Verificar si han pasado 8 días hábiles desde la desactivación
                business_days_passed = count_business_days(deactivation_date, now)
                
                if business_days_passed >= 8:
                    qr_codes_to_delete.append(qr_code)
                else:
                    stats['kept'] += 1
            except Exception as e:
                logger.error(f"Error procesando QR {qr_code.id}: {e}")
                stats['errors'] += 1
        
        # Eliminar los códigos QR que cumplen la condición
        for qr_code in qr_codes_to_delete:
            try:
                logger.info(f"Eliminando código QR {qr_code.code} (desactivado hace {count_business_days(get_deactivation_date(qr_code), now)} días hábiles)")
                db.delete(qr_code)
                stats['deleted'] += 1
            except Exception as e:
                logger.error(f"Error eliminando QR {qr_code.id}: {e}")
                stats['errors'] += 1
        
        if qr_codes_to_delete:
            db.commit()
            logger.info(f"✅ Limpieza de códigos QR completada: {stats['deleted']} eliminados, {stats['kept']} conservados")
        else:
            logger.info(f"✅ Limpieza de códigos QR completada: No hay códigos para eliminar")
        
        return stats
        
    except Exception as e:
        logger.error(f"Error en limpieza de códigos QR: {e}", exc_info=True)
        if should_close_db:
            db.rollback()
        return {
            'checked': 0,
            'deleted': 0,
            'kept': 0,
            'errors': 1
        }
    finally:
        if should_close_db:
            db.close()

