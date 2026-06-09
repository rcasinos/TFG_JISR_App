from pydantic import BaseModel, Field


class RoiRequest(BaseModel):
    clima: str
    riesgo_antiaereo: float = Field(ge=0.0, le=1.0)
    dwelling_time: int
    sensor_usado: str
    inversion_mop: float
    beneficio_moe: float


class RoiResponse(BaseModel):
    probabilidad_exito_ia: float
    micro_roi_calculado: float
    is_viable: bool


class GroundTruthRequest(BaseModel):
    clima: str
    riesgo_antiaereo: float = Field(ge=0.0, le=1.0)
    dwelling_time: int
    sensor_usado: str
    exito_real: bool
    mop_real_pvo: float | None = None
    moe_real_pvo: float | None = None
