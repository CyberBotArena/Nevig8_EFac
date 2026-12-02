
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.facility import FacilityResponse
from app.services.discovery_service import DiscoveryService


router = APIRouter(
    prefix="/facilities",
    tags=["Facilities"]
)


@router.get(
    "",
    response_model=list[FacilityResponse]
)
def list_facilities(

    search: str | None = Query(
        default=None,
        max_length=100
    ),

    building_id: int | None = Query(
        default=None,
        gt=0
    ),

    floor_id: int | None = Query(
        default=None,
        gt=0
    ),

    facility_type: str | None = Query(
        default=None,
        max_length=50
    ),

    limit: int = Query(
        default=50,
        ge=1,
        le=100
    ),

    offset: int = Query(
        default=0,
        ge=0
    ),

    db: Session = Depends(get_db)
):

    service = DiscoveryService(db)

    return service.list_facilities(
        search=search,
        building_id=building_id,
        floor_id=floor_id,
        facility_type=facility_type,
        limit=limit,
        offset=offset
    )


@router.get(
    "/{facility_id}",
    response_model=FacilityResponse
)
def get_facility(
    facility_id: int,
    db: Session = Depends(get_db)
):

    service = DiscoveryService(db)

    facility = service.get_facility(facility_id)

    if facility is None:

        raise HTTPException(
            status_code=404,
            detail="Facility not found"
        )

    return facility
