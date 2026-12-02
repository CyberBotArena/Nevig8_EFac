
from pydantic import BaseModel


class FacilityResponse(BaseModel):

    id: int
    name: str
    facility_type: str

    room_code: str | None = None
    department: str | None = None
    description: str | None = None

    building_id: int
    building_name: str

    floor_id: int
    floor_name: str
    floor_level: int

    node_id: int | None = None

    navigation_available: bool
    arrival_confirmation_available: bool
