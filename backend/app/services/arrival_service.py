
from sqlalchemy.orm import Session

from app.repositories.checkpoint_repository import (
    CheckpointRepository
)

from app.repositories.discovery_repository import (
    DiscoveryRepository
)

from app.services.routing_service import (
    RoutingService,
    RoutingError
)

from app.schemas.arrival import (
    ArrivalRequest,
    ArrivalResponse
)


class ArrivalService:

    def __init__(self, db: Session):

        self.checkpoints = CheckpointRepository(db)

        self.discovery = DiscoveryRepository(db)

        self.routing = RoutingService(db)

    def verify_arrival(
        self,
        request: ArrivalRequest
    ) -> ArrivalResponse:

        # 1. Resolve the expected destination

        facility, destination_name = (
            self.routing.resolve_destination(request)
        )

        expected_node_id = facility.node_id

        # 2. Check whether arrival confirmation
        # is available for this destination

        active_qr_nodes = (
            self.discovery.get_active_qr_node_ids(
                {expected_node_id}
            )
        )

        if expected_node_id not in active_qr_nodes:

            raise RoutingError(
                "Arrival confirmation is not available "
                "for this destination",
                409
            )

        # 3. Retrieve the scanned QR checkpoint

        checkpoint = self.checkpoints.get_by_code(
            request.scanned_checkpoint_code.strip()
        )

        if checkpoint is None:

            raise RoutingError(
                "Scanned checkpoint not found",
                404
            )

        # 4. Check whether the QR is active

        if not checkpoint.is_active:

            raise RoutingError(
                "Scanned checkpoint is inactive",
                410
            )

        # 5. Retrieve scanned location information

        node = checkpoint.node

        floor = node.floor

        if floor is None:

            raise RoutingError(
                "Scanned checkpoint has no indoor location",
                409
            )

        building = floor.building

        # 6. Compare expected and scanned nodes

        arrived = (
            checkpoint.node_id == expected_node_id
        )

        # 7. Generate the appropriate message

        if arrived:

            message = (
                f"Arrival confirmed. You have reached "
                f"{facility.name}."
            )

        else:

            message = (
                f"You are at {checkpoint.label}. "
                f"Your destination is {facility.name}."
            )

        # 8. Return arrival confirmation result

        return ArrivalResponse(

            arrived=arrived,

            message=message,

            destination_type=request.destination_type,

            destination_id=request.destination_id,

            destination_name=destination_name,

            expected_facility_id=facility.id,

            expected_facility_name=facility.name,

            expected_node_id=expected_node_id,

            scanned_checkpoint_code=checkpoint.code,

            scanned_location_name=checkpoint.label,

            scanned_node_id=node.id,

            scanned_floor_name=floor.name,

            scanned_building_name=building.name
        )
