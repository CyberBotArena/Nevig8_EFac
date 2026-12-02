
from typing import Literal

from pydantic import BaseModel, Field


class ArrivalRequest(BaseModel):

    destination_type: Literal[
        "facility", "asset"
    ]

    destination_id: int = Field(gt=0)

    scanned_checkpoint_code: str = Field(
        min_length=1,
        max_length=100
    )


class ArrivalResponse(BaseModel):

    arrived: bool

    message: str

    destination_type: Literal[
        "facility", "asset"
    ]

    destination_id: int

    destination_name: str

    expected_facility_id: int

    expected_facility_name: str

    expected_node_id: int

    scanned_checkpoint_code: str

    scanned_location_name: str

    scanned_node_id: int

    scanned_floor_name: str

    scanned_building_name: str
