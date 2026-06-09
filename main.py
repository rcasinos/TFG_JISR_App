from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes.ground_truth import router as ground_truth_router
from api.routes.roi_calculator import router as roi_router

app = FastAPI(title="JISR DSS API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(roi_router)
app.include_router(ground_truth_router)
