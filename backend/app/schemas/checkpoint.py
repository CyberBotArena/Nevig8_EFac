
from pydantic import BaseModel


class CheckpointResponse(BaseModel):

    code: str
    label: str

    node_id: int
    node_name: str

    building_id: int
    building_name: str

    floor_id: int
    floor_name: str
    floor_level: int

    x: float
    y: float
    z: float

    is_active: bool
