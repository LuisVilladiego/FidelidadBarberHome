from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
import logging
from decimal import Decimal

from app.core.database import get_db
from app.core.exceptions import NotFoundError, PointsError
from app.schemas import OrderCreate, OrderResponse, OrderItemResponse
from app.models import User, UserRole, Product, Order, OrderItem, OrderStatus, Transaction, TransactionType
from app.api.v1.endpoints.auth import get_current_active_user, get_admin_user
from app.services.points_service import PointsService
from app.services.sms_service import sms_service
from app.utils.error_messages import UserFriendlyError

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/", response_model=OrderResponse)
async def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Crear nuevo pedido"""
    try:
        # Verificar nuevamente que el usuario esté activo (validación adicional)
        db.refresh(current_user)  # Asegurar que tenemos los datos más recientes
        if not current_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No puedes realizar pedidos. Tu cuenta está inactiva. Contacta al administrador."
            )
        
        logger.info(f"Intentando crear pedido para usuario {current_user.id}")
        logger.info(f"Datos del pedido recibidos: {order_data.dict() if hasattr(order_data, 'dict') else order_data}")
        
        # Validar que order_data.items sea una lista
        if not hasattr(order_data, 'items') or not isinstance(order_data.items, list):
            logger.error(f"Error: items no es una lista. Tipo recibido: {type(order_data.items) if hasattr(order_data, 'items') else 'No tiene items'}")
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="El campo 'items' debe ser una lista de productos"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error validando datos del pedido: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Error en los datos del pedido: {str(e)}"
        )
    
    try:
        # Calcular totales
        total_price = Decimal('0')
        total_points = Decimal('0')
        order_items = []
        
        # Validar que haya items
        if not order_data.items or len(order_data.items) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=UserFriendlyError.ORDER_EMPTY
            )
        
        # Verificar productos y calcular totales
        for item_data in order_data.items:
            product = db.query(Product).filter(Product.id == item_data.product_id).first()
            if not product:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=UserFriendlyError.PRODUCT_NOT_FOUND
                )
            
            if not product.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=UserFriendlyError.PRODUCT_UNAVAILABLE
                )
            
            if product.stock < item_data.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=UserFriendlyError.get_friendly_message(
                        'insufficient_stock',
                        {'product_name': product.title}
                    )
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
        
        # Verificar saldo de puntos si se usa (validación temprana)
        if total_points > 0:
            wallet = PointsService.get_wallet(db, current_user.id)
            if wallet.balance < total_points:
                raise PointsError(f"Saldo insuficiente de puntos. Tienes {wallet.balance} puntos, necesitas {total_points} puntos")
        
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
        
        # Redimir puntos si se usan (antes del commit para mantener transacción atómica)
        if total_points > 0:
            # Obtener wallet (ya validado arriba, pero necesitamos la referencia para actualizar)
            wallet = PointsService.get_wallet(db, current_user.id)
            
            # Crear transacción de redención
            order_id_str = str(order.id) if order.id else "pendiente"
            transaction = Transaction(
                wallet_id=wallet.id,
                user_id=current_user.id,
                type=TransactionType.REDEMPTION,
                amount=-total_points,  # Negativo para redención
                description=f"Compra pedido #{order_id_str}",
                metadata=f'{{"order_id": "{order_id_str}"}}'
            )
            
            wallet.balance -= total_points
            wallet.total_redeemed += total_points
            
            db.add(transaction)
            logger.info(f"Puntos redimidos: {total_points} del usuario {current_user.id} para pedido {order.id}")
        
        # Hacer commit de todo junto (pedido, items, stock, puntos)
        db.commit()
        
        # Recargar el pedido con todas las relaciones (items y productos)
        db.refresh(order)
        order = db.query(Order).options(
            joinedload(Order.items).joinedload(OrderItem.product)
        ).filter(Order.id == order.id).first()
        
        # Enviar notificación SMS (opcional, no bloquea si falla)
        try:
            # Obtener saldo actualizado para incluir en el SMS
            wallet_updated = PointsService.get_wallet(db, current_user.id)
            await sms_service.send_order_confirmation(
                phone=current_user.phone,
                order_id=str(order.id),
                total_points=float(total_points) if total_points > 0 else None,
                new_balance=float(wallet_updated.balance) if wallet_updated else None
            )
            logger.info(f"✅ SMS de confirmación de pedido enviado a {current_user.phone}")
        except Exception as e:
            logger.warning(f"⚠️  Error enviando SMS de confirmación (no crítico): {e}")
        
        logger.info(f"Pedido creado por usuario {current_user.id}: {order.id}")
        return order
        
    except HTTPException:
        raise
    except PointsError as e:
        logger.error(f"Error de puntos al crear pedido: {e}", exc_info=True)
        # Determinar el tipo de error de puntos
        error_msg = str(e).lower()
        if 'insufficient' in error_msg or 'suficiente' in error_msg:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=UserFriendlyError.INSUFFICIENT_POINTS
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=UserFriendlyError.POINTS_ERROR
            )
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        logger.error(f"Error inesperado al crear pedido: {e}")
        logger.error(f"Traceback completo:\n{error_trace}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear el pedido: {str(e)}"
        )


@router.get("/", response_model=List[OrderResponse])
async def get_orders(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Obtener pedidos del usuario actual"""
    orders = db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.product)
    ).filter(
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
    from sqlalchemy.orm import joinedload
    
    order = db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.product)
    ).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UserFriendlyError.ORDER_NOT_FOUND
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
            detail=UserFriendlyError.ORDER_NOT_FOUND
        )
    
    if order.status not in [OrderStatus.PENDING, OrderStatus.CONFIRMED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=UserFriendlyError.ORDER_CANNOT_CANCEL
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
    status: Optional[str] = None,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Obtener todos los pedidos (solo administradores)"""
    from sqlalchemy.orm import joinedload
    
    query = db.query(Order).options(
        joinedload(Order.items).joinedload(OrderItem.product)
    )
    
    if status:
        try:
            order_status = OrderStatus(status)
            query = query.filter(Order.status == order_status)
        except ValueError:
            # Si el status no es válido, ignorarlo
            pass
    
    orders = query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
    return orders


@router.put("/{order_id}/status")
async def update_order_status(
    order_id: str,
    new_status: str = Query(..., description="Nuevo estado del pedido"),
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Actualizar estado del pedido (solo administradores)"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UserFriendlyError.ORDER_NOT_FOUND
        )
    
    # Validar y convertir el status
    try:
        order_status = OrderStatus(new_status)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=UserFriendlyError.INVALID_ORDER_STATUS
        )
    
    order.status = order_status
    db.commit()
    
    logger.info(f"Estado de pedido actualizado por admin {admin_user.id}: {order.id} -> {order_status}")
    return {"message": "Estado del pedido actualizado correctamente"}



