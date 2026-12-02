
from typing import Literal

from pydantic import BaseModel, Field


class RouteRequest(BaseModel):

    start_checkpoint_code: str = Field(
        min_length=1,
        max_length=100
    )

    destination_type: Literal[
        "facility", "asset"
    ]

    destination_id: int = Field(gt=0)

    metric: Literal[
        "distance", "time"
    ] = "distance"

    stair_free: bool = False


class RouteNodeResponse(BaseModel):

    node_id: int
    name: str
    node_type: str

    building_id: int
    floor_id: int
    floor_name: str
    floor_level: int

    x: float
    y: float
    z: float


class RouteEdgeResponse(BaseModel):

    edge_id: int

    from_node_id: int
    to_node_id: int

    distance_m: float
    estimated_time_s: float

    connection_type: str
    accessible: bool


class RouteDestinationResponse(BaseModel):

    destination_type: Literal[
        "facility", "asset"
    ]

    destination_id: int
    destination_name: str

    facility_id: int
    facility_name: str

    room_code: str | None = None

    arrival_confirmation_available: bool


class NavigationInstruction(BaseModel):

    step: int

    instruction: str

    from_node_id: int
    to_node_id: int

    floor_id: int
    target_floor_id: int

    distance_m: float
    estimated_time_s: float


class RouteResponse(BaseModel):

    algorithm: str

    metric: Literal[
        "distance", "time"
    ]

    stair_free: bool

    start: RouteNodeResponse

    destination: RouteDestinationResponse

    total_distance_m: float
    total_time_s: float
    total_cost: float

    nodes_explored: int
    execution_time_ms: float

    path: list[RouteNodeResponse]

    edges: list[RouteEdgeResponse]

    instructions: list[NavigationInstruction]
