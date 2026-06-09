import random

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["ROI"])


class ROIRequest(BaseModel):
    inversion_mop: float
    beneficio_moe: float
    clima: str


class ROIResponse(BaseModel):
    roi: float
    prob_exito_ia: float
    is_viable: bool


@router.post("/calculate-roi", response_model=ROIResponse)
def calculate_roi(payload: ROIRequest) -> ROIResponse:
    if payload.inversion_mop == 0:
        raise HTTPException(status_code=422, detail="inversion_mop no puede ser 0")

    prob_exito_ia = round(random.uniform(0.1, 0.9), 4)
    roi = (((payload.beneficio_moe * prob_exito_ia) - payload.inversion_mop) / payload.inversion_mop) * 100

    return ROIResponse(
        roi=round(roi, 2),
        prob_exito_ia=prob_exito_ia,
        is_viable=roi > 0,
    )
