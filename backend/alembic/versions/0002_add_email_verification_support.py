"""Add email verification support

Revision ID: 0002
Revises: 0001
Create Date: 2025-01-11 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Agregar campo email_verified a la tabla users
    op.add_column('users', sa.Column('email_verified', sa.Boolean(), nullable=False, server_default='false'))
    
    # Actualizar la tabla otp_codes para soportar email
    # Primero hacer phone nullable
    op.alter_column('otp_codes', 'phone',
                    existing_type=sa.String(length=20),
                    nullable=True)
    
    # Agregar columna email
    op.add_column('otp_codes', sa.Column('email', sa.String(length=255), nullable=True))
    
    # Agregar columna otp_type
    op.add_column('otp_codes', sa.Column('otp_type', sa.String(length=20), nullable=False, server_default='phone'))
    
    # Crear índices para email
    op.create_index(op.f('ix_otp_codes_email'), 'otp_codes', ['email'], unique=False)


def downgrade() -> None:
    # Eliminar índices
    op.drop_index(op.f('ix_otp_codes_email'), table_name='otp_codes')
    
    # Eliminar columnas de otp_codes
    op.drop_column('otp_codes', 'otp_type')
    op.drop_column('otp_codes', 'email')
    
    # Hacer phone no nullable nuevamente
    op.alter_column('otp_codes', 'phone',
                    existing_type=sa.String(length=20),
                    nullable=False)
    
    # Eliminar columna email_verified de users
    op.drop_column('users', 'email_verified')





