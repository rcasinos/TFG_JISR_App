"""Add gold.historical_missions table for ML feedback loop

Revision ID: 002
Revises: 001
Create Date: 2026-06-10
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "historical_missions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("clima", sa.String(50), nullable=False),
        sa.Column("riesgo_antiaereo", sa.Numeric(5, 4), nullable=False),
        sa.Column("dwelling_time", sa.Integer(), nullable=False),
        sa.Column("sensor_usado", sa.String(100), nullable=False),
        sa.Column("exito_real", sa.Boolean(), nullable=False),
        sa.Column("mop_real_pvo", sa.Numeric(10, 4)),
        sa.Column("moe_real_pvo", sa.Numeric(10, 4)),
        sa.Column("micro_roi_real", sa.Numeric(10, 4)),
        sa.Column("fecha_mision", sa.Date(), server_default=sa.text("CURRENT_DATE"), nullable=False),
        sa.Column("registrado_en", sa.TIMESTAMP(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        schema="gold",
    )


def downgrade() -> None:
    op.drop_table("historical_missions", schema="gold")
