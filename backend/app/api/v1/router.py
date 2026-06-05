from fastapi import APIRouter

from app.api.v1.decision_engine import router as decision_engine_router
from app.api.v1.ingestion import router as ingestion_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(decision_engine_router)
api_router.include_router(ingestion_router)
