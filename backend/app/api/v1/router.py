
from fastapi import APIRouter

from app.api.v1.endpoints import (
    checkpoints,
    buildings,
    facilities,
    assets
)


api_router = APIRouter(
    prefix="/api/v1"
)


api_router.include_router(checkpoints.router)
api_router.include_router(buildings.router)
api_router.include_router(facilities.router)
api_router.include_router(assets.router)
