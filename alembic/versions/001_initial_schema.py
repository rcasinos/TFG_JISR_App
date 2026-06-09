"""Initial schema — Bronze, Silver, Gold layers (JISR Datalake)

Revision ID: 001
Revises:
Create Date: 2026-06-07
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# ---------------------------------------------------------------------------
# UPGRADE
# ---------------------------------------------------------------------------

def upgrade() -> None:
    # ------------------------------------------------------------------
    # BRONZE — raw ingest, data never mutated
    # ------------------------------------------------------------------
    op.create_table(
        "raw_intelligence_reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("origen", sa.String(100)),
        sa.Column("texto_bruto", sa.Text()),
        sa.Column("json_metadata", postgresql.JSONB()),
        sa.Column(
            "received_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        schema="bronze",
    )

    op.create_table(
        "raw_mission_requests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("peticion_bruta", sa.Text()),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        schema="bronze",
    )

    # ------------------------------------------------------------------
    # SILVER — structured COPD ontology
    # ------------------------------------------------------------------
    op.create_table(
        "end_states",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("descripcion", sa.String(255), nullable=False),
        sa.Column("estado", sa.String(50), server_default="ACTIVO"),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "estado IN ('ACTIVO', 'INACTIVO', 'COMPLETADO')",
            name="ck_end_states_estado",
        ),
        schema="silver",
    )

    op.create_table(
        "lines_of_operation",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "end_state_id",
            sa.Integer(),
            sa.ForeignKey("silver.end_states.id"),
        ),
        sa.Column("nombre", sa.String(255), nullable=False),
        sa.Column("descripcion", sa.Text()),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        schema="silver",
    )

    op.create_table(
        "decisive_points",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "loo_id",
            sa.Integer(),
            sa.ForeignKey("silver.lines_of_operation.id"),
        ),
        sa.Column("descripcion", sa.String(255), nullable=False),
        sa.Column("estado", sa.String(50), server_default="PENDIENTE"),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "estado IN ('PENDIENTE', 'EN_CURSO', 'ALCANZADO')",
            name="ck_decisive_points_estado",
        ),
        schema="silver",
    )

    op.create_table(
        "sensor_catalog",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tipo_medio", sa.String(100), nullable=False),
        sa.Column("dominio", sa.String(50)),
        sa.Column("coste_base_mop", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "dominio IN ('AIRE', 'ESPACIO', 'CIBER', 'COGNITIVO', 'MARITIMO', 'TERRESTRE')",
            name="ck_sensor_catalog_dominio",
        ),
        schema="silver",
    )

    op.create_table(
        "intelligence_requirements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "decisive_point_id",
            sa.Integer(),
            sa.ForeignKey("silver.decisive_points.id"),
        ),
        sa.Column("tipo_requerimiento", sa.String(10)),
        sa.Column("pregunta", sa.Text(), nullable=False),
        sa.Column("dwelling_time_minutos", sa.Integer()),
        # Replaces meteorologia_restriccion VARCHAR — must be numeric for MOP calculation
        sa.Column("visibilidad_minima_km", sa.Integer()),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "tipo_requerimiento IN ('PIR', 'EEI', 'SIR')",
            name="ck_ir_tipo_requerimiento",
        ),
        schema="silver",
    )

    op.create_table(
        "missions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "requirement_id",
            sa.Integer(),
            sa.ForeignKey("silver.intelligence_requirements.id"),
            nullable=False,
        ),
        sa.Column(
            "sensor_id",
            sa.Integer(),
            sa.ForeignKey("silver.sensor_catalog.id"),
            nullable=False,
        ),
        # Environmental variables (MOP inputs)
        sa.Column("nubosidad_porcentaje", sa.Integer()),
        sa.Column("riesgo_antiaereo_porcentaje", sa.Integer()),
        # Expected benefits (MOE — Modelo Gogova/IAROI)
        sa.Column("moe_certeza_esperada", sa.Integer()),
        sa.Column("moe_anticipacion_esperada", sa.Integer()),
        # Static investment (MOP)
        sa.Column("mop_coste_recurso", sa.Integer()),
        # AI prediction + ROI (filled by engine at evaluation time)
        sa.Column("probabilidad_exito_ia", sa.Numeric(4, 3)),  # 0.000–1.000
        sa.Column("roi_esperado_porcentaje", sa.Numeric(7, 2)),
        # Lifecycle
        sa.Column(
            "estado_mision",
            sa.String(50),
            server_default="PROPUESTA",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("executed_at", sa.TIMESTAMP()),
        # Ground truth — filled after execution for ML retraining feedback loop
        sa.Column("mop_real_gastado", sa.Integer()),
        sa.Column("moe_real_obtenido", sa.Integer()),
        sa.Column("roi_real_final", sa.Numeric(7, 2)),
        sa.CheckConstraint(
            "estado_mision IN ('PROPUESTA', 'APROBADA', 'RECHAZADA', 'EJECUTADA', 'CANCELADA')",
            name="ck_missions_estado_mision",
        ),
        sa.CheckConstraint(
            "probabilidad_exito_ia IS NULL OR (probabilidad_exito_ia >= 0 AND probabilidad_exito_ia <= 1)",
            name="ck_missions_probabilidad_ia",
        ),
        schema="silver",
    )

    op.create_table(
        "commander_decisions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "mission_id",
            sa.Integer(),
            sa.ForeignKey("silver.missions.id"),
            nullable=False,
        ),
        sa.Column("decision", sa.String(20), nullable=False),
        sa.Column("justificacion", sa.Text()),
        sa.Column(
            "decided_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "decision IN ('APROBADA', 'RECHAZADA', 'MODIFICADA')",
            name="ck_commander_decisions_decision",
        ),
        schema="silver",
    )

    # ------------------------------------------------------------------
    # GOLD — ML training view (read-only, never write directly)
    # ------------------------------------------------------------------
    op.execute(
        """
        CREATE OR REPLACE VIEW gold.ml_training_dataset AS
        SELECT
            m.id                          AS mission_id,
            s.tipo_medio                  AS sensor_type,
            s.dominio                     AS sensor_domain,
            m.nubosidad_porcentaje        AS weather_clouds,
            m.riesgo_antiaereo_porcentaje AS threat_level,
            r.dwelling_time_minutos       AS dwelling_time,
            r.visibilidad_minima_km       AS min_visibility_km,
            m.moe_real_obtenido           AS real_benefit,
            m.mop_real_gastado            AS real_cost,
            m.roi_real_final              AS real_roi,
            CASE
                WHEN m.moe_real_obtenido >= (m.moe_certeza_esperada * 0.8) THEN 1
                ELSE 0
            END                           AS success_label
        FROM silver.missions m
        JOIN silver.sensor_catalog s            ON m.sensor_id       = s.id
        JOIN silver.intelligence_requirements r ON m.requirement_id  = r.id
        WHERE m.estado_mision    = 'EJECUTADA'
          AND m.moe_real_obtenido IS NOT NULL
        """
    )

    # ------------------------------------------------------------------
    # SEED DATA — static sensor catalogue (PVO base costs)
    # ------------------------------------------------------------------
    op.execute(
        """
        INSERT INTO silver.sensor_catalog (tipo_medio, dominio, coste_base_mop) VALUES
            ('Dron Táctico (UAV)',       'AIRE',      20),
            ('Dron Estratégico (MQ-9)', 'AIRE',      50),
            ('Satélite Óptico (LEO)',   'ESPACIO',   80),
            ('Célula Analistas OSINT',  'COGNITIVO',  5),
            ('Célula Ciberinteligencia','CIBER',      15)
        """
    )


# ---------------------------------------------------------------------------
# DOWNGRADE
# ---------------------------------------------------------------------------

def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS gold.ml_training_dataset")
    op.drop_table("commander_decisions", schema="silver")
    op.drop_table("missions", schema="silver")
    op.drop_table("intelligence_requirements", schema="silver")
    op.drop_table("sensor_catalog", schema="silver")
    op.drop_table("decisive_points", schema="silver")
    op.drop_table("lines_of_operation", schema="silver")
    op.drop_table("end_states", schema="silver")
    op.drop_table("raw_mission_requests", schema="bronze")
    op.drop_table("raw_intelligence_reports", schema="bronze")
    op.execute("DROP SCHEMA IF EXISTS gold CASCADE")
    op.execute("DROP SCHEMA IF EXISTS silver CASCADE")
    op.execute("DROP SCHEMA IF EXISTS bronze CASCADE")
