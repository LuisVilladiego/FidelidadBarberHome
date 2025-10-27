from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, qr_codes, products, orders, pqrs, admin

api_router = APIRouter()

# Incluir todos los endpoints
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(qr_codes.router, prefix="/qr", tags=["qr-codes"])
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(orders.router, prefix="/orders", tags=["orders"])
api_router.include_router(pqrs.router, prefix="/pqrs", tags=["pqrs"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])



