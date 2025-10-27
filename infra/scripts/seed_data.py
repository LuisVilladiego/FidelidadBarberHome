#!/usr/bin/env python3
"""
Script para cargar datos iniciales en la base de datos de BarberHome
"""

import asyncio
import sys
import os
from decimal import Decimal
from datetime import datetime, timedelta

# Añadir el directorio backend al path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.models import (
    User, Wallet, Transaction, QRCode, Product, Order, OrderItem, PQR,
    UserRole, TransactionType, QRCodeStatus, OrderStatus, PQRSType, PQRStatus
)
from app.services.auth_service import AuthService

def create_admin_user(db: Session) -> User:
    """Crear usuario administrador"""
    admin_user = User(
        email="admin@barberhome.com",
        phone="+573001234567",
        password_hash=AuthService.get_password_hash("admin123"),
        first_name="Administrador",
        last_name="BarberHome",
        role=UserRole.ADMIN,
        is_active=True,
        is_verified=True
    )
    
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    
    # Crear billetera para el admin
    admin_wallet = Wallet(
        user_id=admin_user.id,
        balance=Decimal('0'),
        total_earned=Decimal('0'),
        total_redeemed=Decimal('0')
    )
    db.add(admin_wallet)
    db.commit()
    
    print(f"✅ Usuario administrador creado: {admin_user.email}")
    return admin_user

def create_test_users(db: Session) -> list[User]:
    """Crear usuarios de prueba"""
    test_users = [
        {
            "email": "cliente1@barberhome.com",
            "phone": "+573001234568",
            "first_name": "Juan",
            "last_name": "Pérez",
            "password": "cliente123"
        },
        {
            "email": "cliente2@barberhome.com",
            "phone": "+573001234569",
            "first_name": "María",
            "last_name": "González",
            "password": "cliente123"
        },
        {
            "email": "barbero1@barberhome.com",
            "phone": "+573001234570",
            "first_name": "Carlos",
            "last_name": "Rodríguez",
            "password": "barbero123",
            "role": UserRole.BARBER
        }
    ]
    
    created_users = []
    
    for user_data in test_users:
        user = User(
            email=user_data["email"],
            phone=user_data["phone"],
            password_hash=AuthService.get_password_hash(user_data["password"]),
            first_name=user_data["first_name"],
            last_name=user_data["last_name"],
            role=user_data.get("role", UserRole.CLIENT),
            is_active=True,
            is_verified=True
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Crear billetera
        wallet = Wallet(
            user_id=user.id,
            balance=Decimal('0'),
            total_earned=Decimal('0'),
            total_redeemed=Decimal('0')
        )
        db.add(wallet)
        db.commit()
        
        created_users.append(user)
        print(f"✅ Usuario creado: {user.email}")
    
    return created_users

def create_products(db: Session) -> list[Product]:
    """Crear productos de prueba"""
    products_data = [
        {
            "title": "Corte de Cabello Premium",
            "description": "Corte de cabello profesional con lavado y peinado incluido",
            "price": Decimal('25000'),
            "price_points": Decimal('100'),
            "stock": 50,
            "category": "Servicios",
            "images": ["https://example.com/corte-premium.jpg"]
        },
        {
            "title": "Barba + Bigote",
            "description": "Arreglo completo de barba y bigote con navaja",
            "price": Decimal('15000'),
            "price_points": Decimal('60'),
            "stock": 30,
            "category": "Servicios",
            "images": ["https://example.com/barba-bigote.jpg"]
        },
        {
            "title": "Kit de Cuidado Personal",
            "description": "Kit completo con champú, acondicionador y gel",
            "price": Decimal('45000'),
            "price_points": Decimal('180'),
            "stock": 20,
            "category": "Productos",
            "images": ["https://example.com/kit-cuidado.jpg"]
        },
        {
            "title": "Pomada para Cabello",
            "description": "Pomada de alta fijación para peinados modernos",
            "price": Decimal('18000'),
            "price_points": Decimal('72'),
            "stock": 40,
            "category": "Productos",
            "images": ["https://example.com/pomada.jpg"]
        },
        {
            "title": "Aceite para Barba",
            "description": "Aceite nutritivo para mantener la barba suave y brillante",
            "price": Decimal('22000'),
            "price_points": Decimal('88'),
            "stock": 25,
            "category": "Productos",
            "images": ["https://example.com/aceite-barba.jpg"]
        }
    ]
    
    created_products = []
    
    for product_data in products_data:
        product = Product(**product_data)
        db.add(product)
        db.commit()
        db.refresh(product)
        created_products.append(product)
        print(f"✅ Producto creado: {product.title}")
    
    return created_products

def create_qr_codes(db: Session, admin_user: User) -> list[QRCode]:
    """Crear códigos QR de prueba"""
    qr_codes_data = [
        {
            "value": Decimal('50'),
            "description": "Corte de cabello básico",
            "expires_at": datetime.utcnow() + timedelta(days=30)
        },
        {
            "value": Decimal('75'),
            "description": "Corte de cabello premium",
            "expires_at": datetime.utcnow() + timedelta(days=30)
        },
        {
            "value": Decimal('100'),
            "description": "Servicio completo (corte + barba)",
            "expires_at": datetime.utcnow() + timedelta(days=30)
        }
    ]
    
    created_qr_codes = []
    
    for qr_data in qr_codes_data:
        qr_code = QRCode(
            code=f"BH_{os.urandom(8).hex().upper()}",
            value=qr_data["value"],
            description=qr_data["description"],
            status=QRCodeStatus.ACTIVE,
            issued_by=admin_user.id,
            expires_at=qr_data["expires_at"]
        )
        
        db.add(qr_code)
        db.commit()
        db.refresh(qr_code)
        created_qr_codes.append(qr_code)
        print(f"✅ Código QR creado: {qr_code.code} - {qr_code.description}")
    
    return created_qr_codes

def create_sample_transactions(db: Session, users: list[User]):
    """Crear transacciones de ejemplo"""
    for user in users:
        if user.role == UserRole.CLIENT:
            wallet = db.query(Wallet).filter(Wallet.user_id == user.id).first()
            
            # Transacción de bonificación inicial
            transaction = Transaction(
                wallet_id=wallet.id,
                user_id=user.id,
                type=TransactionType.BONUS,
                amount=Decimal('100'),
                description="Bonificación de bienvenida",
                metadata='{"type": "welcome_bonus"}'
            )
            
            db.add(transaction)
            
            # Actualizar billetera
            wallet.balance += Decimal('100')
            wallet.total_earned += Decimal('100')
            
            db.commit()
            print(f"✅ Transacción de bienvenida creada para {user.email}")

def create_sample_pqrs(db: Session, users: list[User]):
    """Crear PQRS de ejemplo"""
    pqrs_data = [
        {
            "type": PQRSType.SUGGESTION,
            "title": "Sugerencia de horarios",
            "message": "Sería genial que tuvieran horarios extendidos los fines de semana"
        },
        {
            "type": PQRSType.PETITION,
            "title": "Solicitud de servicio",
            "message": "Me gustaría solicitar un servicio de corte a domicilio"
        }
    ]
    
    for i, pqr_data in enumerate(pqrs_data):
        if i < len(users):
            user = users[i]
            pqrs = PQR(
                user_id=user.id,
                type=pqr_data["type"],
                title=pqr_data["title"],
                message=pqr_data["message"],
                status=PQRStatus.OPEN
            )
            
            db.add(pqrs)
            db.commit()
            print(f"✅ PQRS creada: {pqrs.title}")

def main():
    """Función principal para cargar datos iniciales"""
    print("🚀 Iniciando carga de datos iniciales para BarberHome...")
    
    db = SessionLocal()
    
    try:
        # Crear usuario administrador
        admin_user = create_admin_user(db)
        
        # Crear usuarios de prueba
        test_users = create_test_users(db)
        
        # Crear productos
        products = create_products(db)
        
        # Crear códigos QR
        qr_codes = create_qr_codes(db, admin_user)
        
        # Crear transacciones de ejemplo
        create_sample_transactions(db, test_users)
        
        # Crear PQRS de ejemplo
        create_sample_pqrs(db, test_users)
        
        print("\n✅ ¡Datos iniciales cargados exitosamente!")
        print("\n📋 Resumen:")
        print(f"   • 1 usuario administrador")
        print(f"   • {len(test_users)} usuarios de prueba")
        print(f"   • {len(products)} productos")
        print(f"   • {len(qr_codes)} códigos QR")
        print("\n🔑 Credenciales de acceso:")
        print("   Admin: admin@barberhome.com / admin123")
        print("   Cliente 1: cliente1@barberhome.com / cliente123")
        print("   Cliente 2: cliente2@barberhome.com / cliente123")
        print("   Barbero: barbero1@barberhome.com / barbero123")
        
    except Exception as e:
        print(f"❌ Error cargando datos iniciales: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    main()


