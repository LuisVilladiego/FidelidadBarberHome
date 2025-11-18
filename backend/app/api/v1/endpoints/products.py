from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import logging
import json

from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.schemas import (
    ProductCreate, ProductUpdate, ProductResponse, OrderCreate, OrderResponse,
    OrderItemResponse
)
from app.models import User, UserRole, Product, Order, OrderItem, OrderStatus
from app.api.v1.endpoints.auth import get_current_active_user, get_admin_user
from app.services.points_service import PointsService

logger = logging.getLogger(__name__)

router = APIRouter()


def serialize_product(product: Product) -> dict:
    """Serializar producto convirtiendo images de JSON a lista"""
    product_dict = {
        "id": product.id,
        "title": product.title,
        "description": product.description,
        "price": product.price,
        "price_points": product.price_points,
        "stock": product.stock,
        "category": product.category,
        "is_active": product.is_active,
        "created_at": product.created_at,
        "updated_at": product.updated_at,
        "images": []
    }
    
    # Convertir images de JSON a lista
    if product.images:
        try:
            if isinstance(product.images, str):
                product_dict["images"] = json.loads(product.images)
            elif isinstance(product.images, list):
                product_dict["images"] = product.images
        except (json.JSONDecodeError, TypeError):
            # Si hay error, intentar como lista simple
            if isinstance(product.images, str):
                # Si es una cadena simple, convertirla a lista
                product_dict["images"] = [product.images] if product.images else []
            else:
                product_dict["images"] = []
    else:
        product_dict["images"] = []
    
    return product_dict


@router.get("/", response_model=List[ProductResponse])
async def get_products(
    skip: int = 0,
    limit: int = 100,
    category: str = None,
    db: Session = Depends(get_db)
):
    """Obtener lista de productos"""
    query = db.query(Product).filter(Product.is_active == True)
    
    if category:
        query = query.filter(Product.category == category)
    
    products = query.offset(skip).limit(limit).all()
    return [serialize_product(p) for p in products]


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: str,
    db: Session = Depends(get_db)
):
    """Obtener producto por ID"""
    from app.utils.error_messages import UserFriendlyError
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=UserFriendlyError.PRODUCT_NOT_FOUND
        )
    return serialize_product(product)


@router.post("/", response_model=ProductResponse)
async def create_product(
    product_data: ProductCreate,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Crear nuevo producto (solo administradores)"""
    product_dict = product_data.dict()
    
    # Convertir images de lista a JSON string
    if product_dict.get("images"):
        product_dict["images"] = json.dumps(product_dict["images"])
    else:
        product_dict["images"] = None
    
    product = Product(**product_dict)
    db.add(product)
    db.commit()
    db.refresh(product)
    
    logger.info(f"Producto creado por admin {admin_user.id}: {product.title}")
    return serialize_product(product)


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    product_update: ProductUpdate,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Actualizar producto (solo administradores)"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado"
        )
    
    update_data = product_update.dict(exclude_unset=True)
    
    # Convertir images de lista a JSON string si existe
    if "images" in update_data and update_data["images"] is not None:
        update_data["images"] = json.dumps(update_data["images"])
    
    for field, value in update_data.items():
        setattr(product, field, value)
    
    db.commit()
    db.refresh(product)
    
    logger.info(f"Producto actualizado por admin {admin_user.id}: {product.title}")
    return serialize_product(product)


@router.delete("/{product_id}")
async def delete_product(
    product_id: str,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Eliminar producto (solo administradores)"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado"
        )
    
    product.is_active = False
    db.commit()
    
    logger.info(f"Producto eliminado por admin {admin_user.id}: {product.title}")
    return {"message": "Producto eliminado correctamente"}



