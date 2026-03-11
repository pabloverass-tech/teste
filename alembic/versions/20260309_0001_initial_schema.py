"""initial schema

Revision ID: 20260309_0001
Revises: 
Create Date: 2026-03-09 15:00:00
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import ENUM


# revision identifiers, used by Alembic.
revision = '20260309_0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create enums explicitly once; disable implicit CREATE TYPE per table.
    user_role = ENUM('ADMIN', 'INSTRUCTOR', name='user_role', create_type=False)
    category_enum = ENUM('A', 'B', 'AB', 'D', name='category_enum', create_type=False)
    vehicle_type_enum = ENUM('CAR', 'MOTORCYCLE', 'BUS', name='vehicle_type_enum', create_type=False)
    lesson_status_enum = ENUM(
        'SCHEDULED',
        'IN_PROGRESS',
        'FINISHED',
        'PENDING',
        name='lesson_status_enum',
        create_type=False,
    )

    # Some environments may have enums pre-created (e.g., from template DBs).
    # Use conditional DDL to avoid duplicate-object errors.
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_namespace n ON n.oid = t.typnamespace
                WHERE t.typname = 'user_role' AND n.nspname = current_schema()
            ) THEN
                CREATE TYPE user_role AS ENUM ('ADMIN', 'INSTRUCTOR');
            END IF;
        END $$;
        """
    )
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_namespace n ON n.oid = t.typnamespace
                WHERE t.typname = 'category_enum' AND n.nspname = current_schema()
            ) THEN
                CREATE TYPE category_enum AS ENUM ('A', 'B', 'AB', 'D');
            END IF;
        END $$;
        """
    )
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_namespace n ON n.oid = t.typnamespace
                WHERE t.typname = 'vehicle_type_enum' AND n.nspname = current_schema()
            ) THEN
                CREATE TYPE vehicle_type_enum AS ENUM ('CAR', 'MOTORCYCLE', 'BUS');
            END IF;
        END $$;
        """
    )
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_type t
                JOIN pg_namespace n ON n.oid = t.typnamespace
                WHERE t.typname = 'lesson_status_enum' AND n.nspname = current_schema()
            ) THEN
                CREATE TYPE lesson_status_enum AS ENUM ('SCHEDULED', 'IN_PROGRESS', 'FINISHED', 'PENDING');
            END IF;
        END $$;
        """
    )

    op.create_table(
        'instructors',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('full_name', sa.String(length=180), nullable=False),
        sa.Column('cpf', sa.String(length=14), nullable=False),
        sa.Column('vehicle_type', vehicle_type_enum, nullable=False),
        sa.Column('daily_limit', sa.Integer(), nullable=False),
        sa.Column('active', sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('cpf'),
    )

    op.create_table(
        'students',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('full_name', sa.String(length=180), nullable=False),
        sa.Column('cpf', sa.String(length=14), nullable=False),
        sa.Column('phone', sa.String(length=25), nullable=False),
        sa.Column('category', category_enum, nullable=False),
        sa.Column('renach', sa.String(length=20), nullable=False),
        sa.Column('contracted_lessons', sa.Integer(), nullable=False),
        sa.Column('lesson_balance', sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('cpf'),
        sa.UniqueConstraint('renach'),
    )

    op.create_table(
        'vehicles',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('plate', sa.String(length=16), nullable=False),
        sa.Column('vehicle_type', vehicle_type_enum, nullable=False),
        sa.Column('category', category_enum, nullable=False),
        sa.Column('active', sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('plate'),
    )

    op.create_table(
        'users',
        sa.Column('username', sa.String(length=60), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('role', user_role, nullable=False),
        sa.Column('instructor_id', sa.Uuid(), nullable=True),
        sa.ForeignKeyConstraint(['instructor_id'], ['instructors.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('username'),
    )

    op.create_table(
        'waitlist_entries',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('student_id', sa.Uuid(), nullable=False),
        sa.Column('desired_lessons', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )

    op.create_table(
        'lessons',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('instructor_id', sa.Uuid(), nullable=False),
        sa.Column('student_id', sa.Uuid(), nullable=False),
        sa.Column('vehicle_id', sa.Uuid(), nullable=False),
        sa.Column('lesson_date', sa.Date(), nullable=False),
        sa.Column('start_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', lesson_status_enum, nullable=False),
        sa.Column('facial_start_ok', sa.Boolean(), nullable=False),
        sa.Column('facial_end_ok', sa.Boolean(), nullable=False),
        sa.Column('gps_start_ok', sa.Boolean(), nullable=False),
        sa.Column('gps_end_ok', sa.Boolean(), nullable=False),
        sa.Column('gps_points_count', sa.Integer(), nullable=False),
        sa.Column('debited', sa.Boolean(), nullable=False),
        sa.Column('replaced_from_lesson_id', sa.Uuid(), nullable=True),
        sa.ForeignKeyConstraint(['instructor_id'], ['instructors.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['vehicle_id'], ['vehicles.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['replaced_from_lesson_id'], ['lessons.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('instructor_id', 'start_time', name='uq_instructor_start_time'),
    )


def downgrade() -> None:
    op.drop_table('lessons')
    op.drop_table('waitlist_entries')
    op.drop_table('users')
    op.drop_table('vehicles')
    op.drop_table('students')
    op.drop_table('instructors')

    bind = op.get_bind()
    sa.Enum(name='lesson_status_enum').drop(bind, checkfirst=True)
    sa.Enum(name='vehicle_type_enum').drop(bind, checkfirst=True)
    sa.Enum(name='category_enum').drop(bind, checkfirst=True)
    sa.Enum(name='user_role').drop(bind, checkfirst=True)
