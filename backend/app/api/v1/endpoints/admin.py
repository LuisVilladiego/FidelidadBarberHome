from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import logging
from decimal import Decimal

from app.core.database import get_db
from app.schemas import StatsResponse
from app.models import User, UserRole, Product, Order, QRCode, PQR, PQRStatus
from app.api.v1.endpoints.auth import get_admin_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/stats", response_model=StatsResponse)
async def get_stats(
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener estadísticas generales del sistema (solo administradores)"""
    
    # Contar usuarios
    total_users = db.query(User).count()
    
    # Contar productos
    total_products = db.query(Product).filter(Product.is_active == True).count()
    
    # Contar pedidos
    total_orders = db.query(Order).count()
    
    # Contar códigos QR generados por este admin
    from app.models import QRCodeStatus
    total_qr_codes = db.query(QRCode).filter(
        QRCode.issued_by == admin_user.id
    ).count()
    
    # Sumar puntos ganados y redimidos
    from app.models import Transaction, TransactionType
    
    total_points_earned = db.query(func.sum(Transaction.amount)).filter(
        Transaction.type.in_([TransactionType.QR_SCAN, TransactionType.BONUS])
    ).scalar() or Decimal('0')
    
    total_points_redeemed = db.query(func.sum(func.abs(Transaction.amount))).filter(
        Transaction.type == TransactionType.REDEMPTION
    ).scalar() or Decimal('0')
    
    # Contar PQRS activas
    active_pqrs = db.query(PQR).filter(
        PQR.status.in_([PQRStatus.OPEN, PQRStatus.IN_PROGRESS])
    ).count()
    
    # Convertir Decimal a float para serialización JSON
    return StatsResponse(
        total_users=total_users,
        total_products=total_products,
        total_orders=total_orders,
        total_qr_codes=total_qr_codes,
        total_points_earned=float(total_points_earned),
        total_points_redeemed=float(total_points_redeemed),
        active_pqrs=active_pqrs
    )


@router.get("/users/stats")
async def get_users_stats(
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener estadísticas de usuarios (solo administradores)"""
    
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    verified_users = db.query(User).filter(User.is_verified == True).count()
    
    # Usuarios por rol
    clients = db.query(User).filter(User.role == UserRole.CLIENT).count()
    admins = db.query(User).filter(User.role == UserRole.ADMIN).count()
    barbers = db.query(User).filter(User.role == UserRole.BARBER).count()
    
    return {
        "total": total_users,
        "active": active_users,
        "verified": verified_users,
        "by_role": {
            "clients": clients,
            "admins": admins,
            "barbers": barbers
        }
    }


@router.get("/orders/stats")
async def get_orders_stats(
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener estadísticas de pedidos (solo administradores)"""
    
    from app.models import OrderStatus
    
    total_orders = db.query(Order).count()
    pending_orders = db.query(Order).filter(Order.status == OrderStatus.PENDING).count()
    confirmed_orders = db.query(Order).filter(Order.status == OrderStatus.CONFIRMED).count()
    processing_orders = db.query(Order).filter(Order.status == OrderStatus.PROCESSING).count()
    shipped_orders = db.query(Order).filter(Order.status == OrderStatus.SHIPPED).count()
    delivered_orders = db.query(Order).filter(Order.status == OrderStatus.DELIVERED).count()
    cancelled_orders = db.query(Order).filter(Order.status == OrderStatus.CANCELLED).count()
    
    # Ingresos totales
    total_revenue = db.query(func.sum(Order.total_price)).scalar() or Decimal('0')
    total_points_used = db.query(func.sum(Order.total_points)).scalar() or Decimal('0')
    
    return {
        "total": total_orders,
        "by_status": {
            "pending": pending_orders,
            "confirmed": confirmed_orders,
            "processing": processing_orders,
            "shipped": shipped_orders,
            "delivered": delivered_orders,
            "cancelled": cancelled_orders
        },
        "revenue": {
            "total_money": float(total_revenue),
            "total_points": float(total_points_used)
        }
    }


@router.get("/qr-codes/stats")
async def get_qr_codes_stats(
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener estadísticas de códigos QR (solo administradores)"""
    
    from app.models import QRCodeStatus
    
    total_qr_codes = db.query(QRCode).count()
    active_qr_codes = db.query(QRCode).filter(QRCode.status == QRCodeStatus.ACTIVE).count()
    used_qr_codes = db.query(QRCode).filter(QRCode.status == QRCodeStatus.USED).count()
    expired_qr_codes = db.query(QRCode).filter(QRCode.status == QRCodeStatus.EXPIRED).count()
    
    # Puntos otorgados por códigos QR
    total_points_from_qr = db.query(func.sum(QRCode.value)).filter(
        QRCode.status == QRCodeStatus.USED
    ).scalar() or Decimal('0')
    
    return {
        "total": total_qr_codes,
        "active": active_qr_codes,
        "used": used_qr_codes,
        "expired": expired_qr_codes,
        "total_points_granted": float(total_points_from_qr)
    }


@router.get("/export/users")
async def export_users(
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Exportar usuarios a CSV (solo administradores)"""
    users = db.query(User).all()
    
    csv_data = "ID,Email,Phone,First Name,Last Name,Role,Active,Verified,Created At\n"
    for user in users:
        csv_data += f"{user.id},{user.email},{user.phone},{user.first_name},{user.last_name},{user.role.value},{user.is_active},{user.is_verified},{user.created_at}\n"
    
    return {"csv_data": csv_data}


@router.get("/export/orders")
async def export_orders(
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Exportar pedidos a CSV (solo administradores)"""
    orders = db.query(Order).all()
    
    csv_data = "ID,User ID,Total Price,Total Points,Status,Created At\n"
    for order in orders:
        csv_data += f"{order.id},{order.user_id},{order.total_price},{order.total_points},{order.status.value},{order.created_at}\n"
    
    return {"csv_data": csv_data}



