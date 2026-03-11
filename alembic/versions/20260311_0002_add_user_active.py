"""add active flag to users

Revision ID: 20260311_0002
Revises: 20260309_0001
Create Date: 2026-03-11 00:00:00
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '20260311_0002'
down_revision = '20260309_0001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('users', sa.Column('active', sa.Boolean(), nullable=False, server_default=sa.true()))
    op.alter_column('users', 'active', server_default=None)


def downgrade() -> None:
    op.drop_column('users', 'active')
