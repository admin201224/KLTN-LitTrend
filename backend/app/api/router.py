from fastapi import APIRouter
from backend.app.api.routes import analysis, health, history, checkpoints, market

api_router = APIRouter()

api_router.include_router(analysis.router, prefix="/v1", tags=["analysis"])
api_router.include_router(health.router, prefix="/v1/health", tags=["health"])
api_router.include_router(history.router, prefix="/v1", tags=["history"])
api_router.include_router(checkpoints.router, prefix="/v1/checkpoints", tags=["checkpoints"])
api_router.include_router(market.router, prefix="/v1/market", tags=["market"])
