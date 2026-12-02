
from sqlalchemy.orm import Session

from app.models import QRCheckpoint

from app.repositories.checkpoint_repository import (
    CheckpointRepository
)

from app.schemas.checkpoint import CheckpointResponse


class CheckpointNotFoundError(Exception):
    pass


class CheckpointInactiveError(Exception):
    pass


class InvalidCheckpointLocationError(Exception):
    pass


class CheckpointService:

    def __init__(self, db: Session):
        self.repository = CheckpointRepository(db)

    def _to_response(
        self,
        checkpoint: QRCheckpoint
    ) -> CheckpointResponse:

        node = checkpoint.node
        floor = node.floor

        if floor is None:
            raise InvalidCheckpointLocationError(
                "Checkpoint has no indoor location"
            )

        building = floor.building

        return CheckpointResponse(
            code=checkpoint.code,
            label=checkpoint.label,
            node_id=node.id,
            node_name=node.name,
            building_id=building.id,
            building_name=building.name,
            floor_id=floor.id,
            floor_name=floor.name,
            floor_level=floor.level,
            x=node.x,
            y=node.y,
            z=node.z,
            is_active=checkpoint.is_active
        )

    def identify(
        self,
        code: str
    ) -> CheckpointResponse:

        checkpoint = self.repository.get_by_code(
            code.strip()
        )

        if checkpoint is None:
            raise CheckpointNotFoundError(
                "QR checkpoint not found"
            )

        if not checkpoint.is_active:
            raise CheckpointInactiveError(
                "QR checkpoint is inactive"
            )

        return self._to_response(checkpoint)

    def list_active(self) -> list[CheckpointResponse]:

        checkpoints = self.repository.get_all_active()

        return [
            self._to_response(checkpoint)
            for checkpoint in checkpoints
        ]
