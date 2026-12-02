
from pydantic import BaseModel

from app.schemas.facility import FacilityResponse


class AssetResponse(BaseModel):

    id: int
    name: str
    asset_type: str

    category: str | None = None
    description: str | None = None
    resource_url: str | None = None

    facility: FacilityResponse | None = None

    navigation_available: bool
    arrival_confirmation_available: bool
