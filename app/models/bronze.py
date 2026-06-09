from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, func
from sqlalchemy.dialects.postgresql import JSONB

from app.db.base import Base

_SCHEMA = "bronze"


class RawIntelligenceReport(Base):
    __tablename__ = "raw_intelligence_reports"
    __table_args__ = {"schema": _SCHEMA}

    id = Column(Integer, primary_key=True)
    origen = Column(String(100))
    texto_bruto = Column(Text)
    json_metadata = Column(JSONB)
    received_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)


class RawMissionRequest(Base):
    __tablename__ = "raw_mission_requests"
    __table_args__ = {"schema": _SCHEMA}

    id = Column(Integer, primary_key=True)
    peticion_bruta = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)
