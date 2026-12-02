
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.building import BuildingResponse
from app.services.discovery_service import DiscoveryService


router = APIRouter(
    prefix="/buildings",
    tags=["Buildings"]
)


@router.get(
    "",
    response_model=list[BuildingResponse]
)
def list_buildings(
    db: Session = Depends(get_db)
):

    service = DiscoveryService(db)

    return service.list_buildings()
