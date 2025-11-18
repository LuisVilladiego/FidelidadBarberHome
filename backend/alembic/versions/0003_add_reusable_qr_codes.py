"""Add reusable QR codes support

Revision ID: 0003
Revises: 0002
Create Date: 2025-01-13 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Agregar campos max_uses y use_count a la tabla qr_codes
    op.add_column('qr_codes', sa.Column('max_uses', sa.Integer(), nullable=True))
    op.add_column('qr_codes', sa.Column('use_count', sa.Integer(), nullable=False, server_default='0'))
    
    # Crear tabla qr_code_usages para rastrear cada uso de un QR
    op.create_table('qr_code_usages',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('qr_code_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('used_by_user', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('used_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('transaction_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(['qr_code_id'], ['qr_codes.id'], ),
        sa.ForeignKeyConstraint(['used_by_user'], ['users.id'], ),
        sa.ForeignKeyConstraint(['transaction_id'], ['transactions.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Crear índices para mejorar el rendimiento
    op.create_index(op.f('ix_qr_code_usages_qr_code_id'), 'qr_code_usages', ['qr_code_id'], unique=False)
    op.create_index(op.f('ix_qr_code_usages_used_by_user'), 'qr_code_usages', ['used_by_user'], unique=False)
    
    # Actualizar use_count para los QR existentes basándose en los registros de transacciones
    # Esto es para migrar datos existentes
    op.execute("""
        UPDATE qr_codes 
        SET use_count = (
            SELECT COUNT(*) 
            FROM transactions 
            WHERE transactions.metadata_json LIKE '%' || qr_codes.id::text || '%'
            AND transactions.type::text = 'qr_scan'
        )
        WHERE use_count = 0
    """)


def downgrade() -> None:
    # Eliminar índices
    op.drop_index(op.f('ix_qr_code_usages_used_by_user'), table_name='qr_code_usages')
    op.drop_index(op.f('ix_qr_code_usages_qr_code_id'), table_name='qr_code_usages')
    
    # Eliminar tabla qr_code_usages
    op.drop_table('qr_code_usages')
    
    # Eliminar columnas de qr_codes
    op.drop_column('qr_codes', 'use_count')
    op.drop_column('qr_codes', 'max_uses')

