import random

from fastapi import APIRouter, HTTPException

from app.schemas.roi_schema import RoiRequest, RoiResponse

router = APIRouter(prefix="/api", tags=["ROI"])


@router.post("/calculate-roi", response_model=RoiResponse)
def calculate_roi(payload: RoiRequest) -> RoiResponse:
    if payload.inversion_mop == 0:
        raise HTTPException(status_code=422, detail="inversion_mop no puede ser 0")

    prob_exito_ia = round(random.uniform(0.1, 0.9), 4)
    micro_roi = (((payload.beneficio_moe * prob_exito_ia) - payload.inversion_mop) / payload.inversion_mop) * 100

    return RoiResponse(
        probabilidad_exito_ia=prob_exito_ia,
        micro_roi_calculado=round(micro_roi, 2),
        is_viable=micro_roi > 0,
    )
