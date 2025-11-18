"""change_profile_picture_to_text

Revision ID: 0005
Revises: 0004
Create Date: 2024-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None


def upgrade():
    # Cambiar profile_picture de String(500) a Text para soportar imágenes base64
    op.alter_column('users', 'profile_picture',
                    existing_type=sa.String(length=500),
                    type_=sa.Text(),
                    existing_nullable=True)


def downgrade():
    # Revertir a String(500)
    op.alter_column('users', 'profile_picture',
                    existing_type=sa.Text(),
                    type_=sa.String(length=500),
                    existing_nullable=True)

