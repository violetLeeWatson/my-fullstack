"""Add tips to User

Revision ID: a12b3c4d5e6f
Revises: fe56fa70289e
Create Date: 2026-06-29 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'a12b3c4d5e6f'
down_revision = 'fe56fa70289e'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('user', sa.Column('tips', sa.String(length=255), nullable=True))


def downgrade():
    op.drop_column('user', 'tips')
