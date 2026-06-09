from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.gold import HistoricalMission
from app.schemas.roi_schema import GroundTruthRequest

router = APIRouter(prefix="/api", tags=["Ground Truth"])


@router.post("/register-mission-result")
def register_mission_result(
    payload: GroundTruthRequest,
    db: Session = Depends(get_db),
) -> dict:
    record = HistoricalMission(
        clima=payload.clima,
        riesgo_antiaereo=payload.riesgo_antiaereo,
        dwelling_time=payload.dwelling_time,
        sensor_usado=payload.sensor_usado,
        exito_real=payload.exito_real,
        mop_real_pvo=payload.mop_real_pvo,
        moe_real_pvo=payload.moe_real_pvo,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "message": "Mission archived in Datalake for future model retraining.",
        "id": record.id,
    }
