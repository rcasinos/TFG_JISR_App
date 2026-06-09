from sqlalchemy import Boolean, Column, Date, Integer, Numeric, String, TIMESTAMP, func

from app.db.base import Base


class HistoricalMission(Base):
    __tablename__ = "historical_missions"
    __table_args__ = {"schema": "gold"}

    id = Column(Integer, primary_key=True)
    clima = Column(String(50), nullable=False)
    riesgo_antiaereo = Column(Numeric(5, 4), nullable=False)
    dwelling_time = Column(Integer, nullable=False)
    sensor_usado = Column(String(100), nullable=False)
    exito_real = Column(Boolean, nullable=False)
    mop_real_pvo = Column(Numeric(10, 4))
    moe_real_pvo = Column(Numeric(10, 4))
    micro_roi_real = Column(Numeric(10, 4))
    fecha_mision = Column(Date, server_default=func.current_date(), nullable=False)
    registrado_en = Column(TIMESTAMP, server_default=func.now(), nullable=False)
