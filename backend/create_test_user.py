"""Script para crear un usuario de prueba"""
import sys
sys.path.insert(0, '.')

from decimal import Decimal
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models import User, UserRole, Wallet
from app.services.auth_service import AuthService

def create_test_user():
    """Crear usuario de prueba"""
    db = SessionLocal()
    try:
        email = "test@barberhome.com"
        password = "test123"
        
        # Verificar si ya existe
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print(f"⚠️  Usuario {email} ya existe")
            # Actualizar contraseña
            existing.password_hash = AuthService.get_password_hash(password)
            existing.is_active = True
            existing.is_verified = True
            db.commit()
            print(f"✅ Contraseña actualizada para {email}")
            return existing
        
        # Crear nuevo usuario
        user = User(
            email=email,
            phone="+573001234567",
            password_hash=AuthService.get_password_hash(password),
            first_name="Test",
            last_name="User",
            role=UserRole.CLIENT,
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
        
        print(f"✅ Usuario de prueba creado:")
        print(f"   Email: {email}")
        print(f"   Contraseña: {password}")
        return user
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_test_user()

