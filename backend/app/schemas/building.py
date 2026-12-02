
from pydantic import BaseModel, ConfigDict


class BuildingResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    description: str | None = None
