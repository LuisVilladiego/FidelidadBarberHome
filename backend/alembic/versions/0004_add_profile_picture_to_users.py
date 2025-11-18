"""add_profile_picture_to_users

Revision ID: 0004
Revises: 0003
Create Date: 2024-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None


def upgrade():
    # Agregar columna profile_picture a la tabla users
    op.add_column('users', sa.Column('profile_picture', sa.String(length=500), nullable=True))


def downgrade():
    # Eliminar columna profile_picture de la tabla users
    op.drop_column('users', 'profile_picture')



