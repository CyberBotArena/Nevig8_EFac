
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.route import (
    RouteRequest,
    RouteResponse
)

from app.services.routing_service import (
    RoutingService,
    RoutingError
)


router = APIRouter(
    prefix="/routes",
    tags=["Navigation"]
)


@router.post(
    "",
    response_model=RouteResponse,
    summary="Calculate an indoor navigation route",
    responses={
        404: {
            "description": "Location or destination not found"
        },
        409: {
            "description": "Navigation unavailable"
        },
        410: {
            "description": "Starting checkpoint inactive"
        }
    }
)
def calculate_route(
    request: RouteRequest,
    db: Session = Depends(get_db)
):

    service = RoutingService(db)

    try:

        return service.calculate_route(request)

    except RoutingError as error:

        raise HTTPException(
            status_code=error.status_code,
            detail=str(error)
        ) from error
