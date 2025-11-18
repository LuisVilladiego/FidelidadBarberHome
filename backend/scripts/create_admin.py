"""
Script para crear un usuario administrador
"""
import sys
sys.path.insert(0, '.')

from decimal import Decimal
import bcrypt
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models import User, UserRole, Wallet
try:
    from app.services.auth_service import AuthService
except Exception:
    AuthService = None

def create_admin_user():
    """Crear usuario administrador"""
    db = SessionLocal()
    try:
        email = "barberhomeluisvilladiego20@gmail.com"
        password = "1001849133*"
        first_name = "Luis"
        last_name = "Villadiego"
        phone = "+573116962326"  # Formato internacional Colombia
        
        # Verificar si ya existe un usuario con este email
        existing_user = db.query(User).filter(User.email == email).first()
        if existing_user:
            print(f"⚠️  Ya existe un usuario con el email: {email}")
            print("   Actualizando datos del usuario...")
            
            # Actualizar datos del usuario existente
            existing_user.phone = phone
            existing_user.first_name = first_name
            existing_user.last_name = last_name
            # Usar bcrypt directamente para evitar problemas de compatibilidad
            password_bytes = password.encode('utf-8')
            if len(password_bytes) > 72:
                password_bytes = password_bytes[:72]
            existing_user.password_hash = bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode('utf-8')
            existing_user.role = UserRole.ADMIN
            existing_user.is_active = True
            existing_user.is_verified = True
            
            db.commit()
            db.refresh(existing_user)
            
            # Verificar si tiene wallet
            if not existing_user.wallet:
                wallet = Wallet(
                    user_id=existing_user.id,
                    balance=Decimal('0'),
                    total_earned=Decimal('0'),
                    total_redeemed=Decimal('0')
                )
                db.add(wallet)
                db.commit()
            
            print("✅ Usuario administrador actualizado exitosamente")
            print(f"   Email: {email}")
            print(f"   Nombre: {first_name} {last_name}")
            print(f"   Teléfono: {phone}")
            print(f"   Rol: Administrador")
            return existing_user
        
        # Crear usuario administrador nuevo
        # Usar bcrypt directamente para evitar problemas de compatibilidad
        password_bytes = password.encode('utf-8')
        if len(password_bytes) > 72:
            print(f"⚠️  La contraseña es demasiado larga ({len(password_bytes)} bytes), truncando a 72 bytes")
            password_bytes = password_bytes[:72]
        password_hash = bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode('utf-8')
        
        admin = User(
            email=email,
            phone=phone,
            first_name=first_name,
            last_name=last_name,
            password_hash=password_hash,
            role=UserRole.ADMIN,
            is_active=True,
            is_verified=True
        )
        
        db.add(admin)
        db.commit()
        db.refresh(admin)
        
        # Crear billetera para el admin
        wallet = Wallet(
            user_id=admin.id,
            balance=Decimal('0'),
            total_earned=Decimal('0'),
            total_redeemed=Decimal('0')
        )
        db.add(wallet)
        db.commit()
        
        print("✅ Usuario administrador creado exitosamente")
        print(f"   Email: {email}")
        print(f"   Nombre: {first_name} {last_name}")
        print(f"   Teléfono: {phone}")
        print(f"   Rol: Administrador")
        print(f"   Billetera creada correctamente")
        
        return admin
    except Exception as e:
        print(f"❌ Error creando usuario administrador: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()
