from sqlalchemy import (
    CheckConstraint,
    Column,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    TIMESTAMP,
    func,
)

from app.db.base import Base

_SCHEMA = "silver"


class EndState(Base):
    __tablename__ = "end_states"
    __table_args__ = (
        CheckConstraint(
            "estado IN ('ACTIVO', 'INACTIVO', 'COMPLETADO')",
            name="ck_end_states_estado",
        ),
        {"schema": _SCHEMA},
    )

    id = Column(Integer, primary_key=True)
    descripcion = Column(String(255), nullable=False)
    estado = Column(String(50), server_default="ACTIVO")
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)


class LineOfOperation(Base):
    __tablename__ = "lines_of_operation"
    __table_args__ = {"schema": _SCHEMA}

    id = Column(Integer, primary_key=True)
    end_state_id = Column(Integer, ForeignKey("silver.end_states.id"))
    nombre = Column(String(255), nullable=False)
    descripcion = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)


class DecisivePoint(Base):
    __tablename__ = "decisive_points"
    __table_args__ = (
        CheckConstraint(
            "estado IN ('PENDIENTE', 'EN_CURSO', 'ALCANZADO')",
            name="ck_decisive_points_estado",
        ),
        {"schema": _SCHEMA},
    )

    id = Column(Integer, primary_key=True)
    loo_id = Column(Integer, ForeignKey("silver.lines_of_operation.id"))
    descripcion = Column(String(255), nullable=False)
    estado = Column(String(50), server_default="PENDIENTE")
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)


class IntelligenceRequirement(Base):
    """PIR / EEI / SIR linked to a decisive point."""

    __tablename__ = "intelligence_requirements"
    __table_args__ = (
        CheckConstraint(
            "tipo_requerimiento IN ('PIR', 'EEI', 'SIR')",
            name="ck_ir_tipo_requerimiento",
        ),
        {"schema": _SCHEMA},
    )

    id = Column(Integer, primary_key=True)
    decisive_point_id = Column(Integer, ForeignKey("silver.decisive_points.id"))
    tipo_requerimiento = Column(String(10))
    pregunta = Column(Text, nullable=False)
    dwelling_time_minutos = Column(Integer)
    # Renamed from meteorologia_restriccion (VARCHAR) → numeric for MOP calculation
    visibilidad_minima_km = Column(Integer)
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)


class SensorCatalog(Base):
    __tablename__ = "sensor_catalog"
    __table_args__ = (
        CheckConstraint(
            "dominio IN ('AIRE', 'ESPACIO', 'CIBER', 'COGNITIVO', 'MARITIMO', 'TERRESTRE')",
            name="ck_sensor_catalog_dominio",
        ),
        {"schema": _SCHEMA},
    )

    id = Column(Integer, primary_key=True)
    tipo_medio = Column(String(100), nullable=False)
    dominio = Column(String(50))
    coste_base_mop = Column(Integer, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)


class Mission(Base):
    __tablename__ = "missions"
    __table_args__ = (
        CheckConstraint(
            "estado_mision IN ('PROPUESTA', 'APROBADA', 'RECHAZADA', 'EJECUTADA', 'CANCELADA')",
            name="ck_missions_estado_mision",
        ),
        CheckConstraint(
            "probabilidad_exito_ia IS NULL OR (probabilidad_exito_ia >= 0 AND probabilidad_exito_ia <= 1)",
            name="ck_missions_probabilidad_ia",
        ),
        {"schema": _SCHEMA},
    )

    id = Column(Integer, primary_key=True)
    requirement_id = Column(
        Integer, ForeignKey("silver.intelligence_requirements.id"), nullable=False
    )
    sensor_id = Column(
        Integer, ForeignKey("silver.sensor_catalog.id"), nullable=False
    )

    # Environmental variables (MOP inputs)
    nubosidad_porcentaje = Column(Integer)
    riesgo_antiaereo_porcentaje = Column(Integer)

    # Expected benefits (MOE — Modelo Gogova/IAROI)
    moe_certeza_esperada = Column(Integer)
    moe_anticipacion_esperada = Column(Integer)

    # Static investment (MOP)
    mop_coste_recurso = Column(Integer)

    # AI prediction + ROI — filled by the engine at evaluation time
    probabilidad_exito_ia = Column(Numeric(4, 3))  # 0.000–1.000
    roi_esperado_porcentaje = Column(Numeric(7, 2))

    # Mission lifecycle
    estado_mision = Column(String(50), server_default="PROPUESTA", nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    executed_at = Column(TIMESTAMP)

    # Ground truth — filled after execution (feedback loop for ML retraining)
    mop_real_gastado = Column(Integer)
    moe_real_obtenido = Column(Integer)
    roi_real_final = Column(Numeric(7, 2))


class CommanderDecision(Base):
    """Immutable audit log of every commander decision on a mission.

    Kept separate from missions so the full decision history is preserved
    even if the mission state changes (APROBADA → RECHAZADA → MODIFICADA).
    """

    __tablename__ = "commander_decisions"
    __table_args__ = (
        CheckConstraint(
            "decision IN ('APROBADA', 'RECHAZADA', 'MODIFICADA')",
            name="ck_commander_decisions_decision",
        ),
        {"schema": _SCHEMA},
    )

    id = Column(Integer, primary_key=True)
    mission_id = Column(Integer, ForeignKey("silver.missions.id"), nullable=False)
    decision = Column(String(20), nullable=False)
    justificacion = Column(Text)
    decided_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)
