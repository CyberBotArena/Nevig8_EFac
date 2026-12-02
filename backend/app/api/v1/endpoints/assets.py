
from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.asset import AssetResponse
from app.services.discovery_service import DiscoveryService


router = APIRouter(
    prefix="/assets",
    tags=["Assets"]
)


@router.get(
    "",
    response_model=list[AssetResponse]
)
def list_assets(

    search: str | None = Query(
        default=None,
        max_length=100
    ),

    asset_type: Literal[
        "physical", "digital"
    ] | None = None,

    category: str | None = Query(
        default=None,
        max_length=100
    ),

    facility_id: int | None = Query(
        default=None,
        gt=0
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

    return service.list_assets(
        search=search,
        asset_type=asset_type,
        category=category,
        facility_id=facility_id,
        limit=limit,
        offset=offset
    )


@router.get(
    "/{asset_id}",
    response_model=AssetResponse
)
def get_asset(
    asset_id: int,
    db: Session = Depends(get_db)
):

    service = DiscoveryService(db)

    asset = service.get_asset(asset_id)

    if asset is None:

        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )

    return asset
