from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import logging
from decimal import Decimal

from app.core.database import get_db
from app.core.exceptions import NotFoundError, PointsError
from app.schemas import OrderCreate, OrderResponse, OrderItemResponse
from app.models import User, UserRole, Product, Order, OrderItem, OrderStatus
from app.api.v1.endpoints.auth import get_current_active_user, get_admin_user
from app.services.points_service import PointsService
from app.services.sms_service import SMSService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=OrderResponse)
async def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Crear nuevo pedido"""
    # Calcular totales
    total_price = Decimal('0')
    total_points = Decimal('0')
    order_items = []
    
    # Verificar productos y calcular totales
    for item_data in order_data.items:
        product = db.query(Product).filter(Product.id == item_data.product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Producto {item_data.product_id} no encontrado"
            )
        
        if not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Producto {product.title} no está disponible"
            )
        
        if product.stock < item_data.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Stock insuficiente para {product.title}"
            )
        
        item_total_price = product.price * item_data.quantity
        item_total_points = product.price_points * item_data.quantity
        
        total_price += item_total_price
        total_points += item_total_points
        
        order_items.append({
            'product': product,
            'quantity': item_data.quantity,
            'unit_price': product.price,
            'unit_points': product.price_points,
            'total_price': item_total_price,
            'total_points': item_total_points
        })
    
    # Verificar saldo de puntos si se usa
    wallet = PointsService.get_wallet(db, current_user.id)
    if total_points > 0 and wallet.balance < total_points:
        raise PointsError("Saldo insuficiente de puntos")
    
    # Crear pedido
    order = Order(
        user_id=current_user.id,
        total_price=total_price,
        total_points=total_points,
        shipping_address=order_data.shipping_address,
        notes=order_data.notes
    )
    
    db.add(order)
    db.flush()  # Para obtener el ID del pedido
    
    # Crear items del pedido
    for item_data in order_items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item_data['product'].id,
            quantity=item_data['quantity'],
            unit_price=item_data['unit_price'],
            unit_points=item_data['unit_points'],
            total_price=item_data['total_price'],
            total_points=item_data['total_points']
        )
        db.add(order_item)
        
        # Reducir stock
        item_data['product'].stock -= item_data['quantity']
    
    # Redimir puntos si se usan
    if total_points > 0:
        PointsService.redeem_points(
            db,
            current_user.id,
            total_points,
            f"Compra pedido #{order.id}",
            {"order_id": str(order.id)}
        )
    
    db.commit()
    db.refresh(order)
    
    # Enviar notificación SMS
    try:
        await SMSService.send_order_confirmation(current_user.phone, str(order.id))
    except Exception as e:
        logger.error(f"Error enviando SMS de confirmación: {e}")
    
    logger.info(f"Pedido creado por usuario {current_user.id}: {order.id}")
    return order


@router.get("/", response_model=List[OrderResponse])
async def get_orders(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Obtener pedidos del usuario actual"""
    orders = db.query(Order).filter(
        Order.user_id == current_user.id
    ).order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
    
    return orders


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Obtener pedido por ID"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pedido no encontrado"
        )
    
    return order


@router.put("/{order_id}/cancel")
async def cancel_order(
    order_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Cancelar pedido"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pedido no encontrado"
        )
    
    if order.status not in [OrderStatus.PENDING, OrderStatus.CONFIRMED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se puede cancelar este pedido"
        )
    
    order.status = OrderStatus.CANCELLED
    
    # Restaurar stock
    for item in order.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            product.stock += item.quantity
    
    # Restaurar puntos si se usaron
    if order.total_points > 0:
        PointsService.add_points(
            db,
            current_user.id,
            order.total_points,
            f"Reembolso por cancelación pedido #{order.id}",
            {"order_id": str(order.id)}
        )
    
    db.commit()
    
    logger.info(f"Pedido cancelado por usuario {current_user.id}: {order.id}")
    return {"message": "Pedido cancelado correctamente"}


# Endpoints para administradores
@router.get("/admin/all", response_model=List[OrderResponse])
async def get_all_orders(
    skip: int = 0,
    limit: int = 100,
    status: OrderStatus = None,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener todos los pedidos (solo administradores)"""
    query = db.query(Order)
    
    if status:
        query = query.filter(Order.status == status)
    
    orders = query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
    return orders


@router.put("/{order_id}/status")
async def update_order_status(
    order_id: str,
    new_status: OrderStatus,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Actualizar estado del pedido (solo administradores)"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pedido no encontrado"
        )
    
    order.status = new_status
    db.commit()
    
    logger.info(f"Estado de pedido actualizado por admin {admin_user.id}: {order.id} -> {new_status}")
    return {"message": "Estado del pedido actualizado correctamente"}



