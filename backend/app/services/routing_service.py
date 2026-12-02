
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import NavigationNode, Floor

from app.algorithms.dijkstra import dijkstra

from app.repositories.checkpoint_repository import (
    CheckpointRepository
)

from app.repositories.discovery_repository import (
    DiscoveryRepository
)

from app.services.graph_service import GraphService
from app.services.direction_service import DirectionService

from app.schemas.arrival import ArrivalRequest

from app.schemas.route import (
    RouteRequest,
    RouteResponse,
    RouteNodeResponse,
    RouteEdgeResponse,
    RouteDestinationResponse,
)


class RoutingError(Exception):

    def __init__(self, message: str, status_code: int):

        super().__init__(message)

        self.status_code = status_code


class RoutingService:

    def __init__(self, db: Session):

        self.db = db

        self.checkpoints = CheckpointRepository(db)

        self.discovery = DiscoveryRepository(db)

        self.graph_service = GraphService(db)

    def resolve_destination(
        self,
        request: RouteRequest | ArrivalRequest
    ):

        if request.destination_type == "facility":

            facility = self.discovery.get_facility(
                request.destination_id
            )

            if facility is None:

                raise RoutingError(
                    "Facility not found", 404
                )

            destination_name = facility.name

        else:

            asset = self.discovery.get_asset(
                request.destination_id
            )

            if asset is None:

                raise RoutingError(
                    "Asset not found", 404
                )

            if asset.facility is None:

                raise RoutingError(
                    "Asset has no physical location",
                    409
                )

            facility = asset.facility

            destination_name = asset.name

        if facility.node_id is None:

            raise RoutingError(
                "Destination has no navigation node",
                409
            )

        if (
            facility.node is None
            or facility.node.floor_id != facility.floor_id
        ):

            raise RoutingError(
                "Destination location is inconsistent",
                409
            )

        return facility, destination_name

    def _load_route_nodes(
        self,
        node_ids: list[int]
    ) -> dict[int, RouteNodeResponse]:

        statement = (
            select(NavigationNode)
            .options(
                joinedload(NavigationNode.floor)
            )
            .where(
                NavigationNode.id.in_(node_ids)
            )
        )

        nodes = self.db.scalars(statement).all()

        responses = {}

        for node in nodes:

            floor = node.floor

            if floor is None:

                raise RoutingError(
                    "Invalid indoor navigation node",
                    409
                )

            responses[node.id] = RouteNodeResponse(
                node_id=node.id,
                name=node.name,
                node_type=node.node_type,

                building_id=floor.building_id,
                floor_id=floor.id,
                floor_name=floor.name,
                floor_level=floor.level,

                x=node.x,
                y=node.y,
                z=node.z
            )

        if len(responses) != len(set(node_ids)):

            raise RoutingError(
                "Navigation graph has changed. Retry.",
                409
            )

        return responses

    def calculate_route(
        self,
        request: RouteRequest
    ) -> RouteResponse:

        # 1. Identify starting location

        checkpoint = self.checkpoints.get_by_code(
            request.start_checkpoint_code.strip()
        )

        if checkpoint is None:

            raise RoutingError(
                "Starting checkpoint not found",
                404
            )

        if not checkpoint.is_active:

            raise RoutingError(
                "Starting checkpoint is inactive",
                410
            )

        # 2. Identify destination

        facility, destination_name = (
            self.resolve_destination(request)
        )

        # 3. Build the indoor navigation graph

        graph = self.graph_service.build_graph()

        start_node_id = checkpoint.node_id

        destination_node_id = facility.node_id

        if start_node_id not in graph:

            raise RoutingError(
                "Starting location is not navigable",
                409
            )

        if destination_node_id not in graph:

            raise RoutingError(
                "Destination is not navigable",
                409
            )

        # 4. Execute Dijkstra

        result = dijkstra(
            graph=graph,
            start_node_id=start_node_id,
            destination_node_id=destination_node_id,
            metric=request.metric,
            stair_free=request.stair_free
        )

        if result is None:

            raise RoutingError(
                "No route available for the selected "
                "destination and routing preferences",
                409
            )

        # 5. Retrieve route node information

        nodes = self._load_route_nodes(
            result.node_ids
        )

        # 6. Generate navigation instructions

        instructions = DirectionService.generate(
            result,
            nodes
        )

        # 7. Check arrival confirmation support

        active_qr_nodes = (
            self.discovery.get_active_qr_node_ids(
                {destination_node_id}
            )
        )

        destination = RouteDestinationResponse(
            destination_type=request.destination_type,
            destination_id=request.destination_id,
            destination_name=destination_name,

            facility_id=facility.id,
            facility_name=facility.name,

            room_code=facility.room_code,

            arrival_confirmation_available=(
                destination_node_id in active_qr_nodes
            )
        )

        # 8. Return the complete route

        return RouteResponse(

            algorithm="dijkstra",

            metric=request.metric,
            stair_free=request.stair_free,

            start=nodes[start_node_id],

            destination=destination,

            total_distance_m=result.total_distance_m,
            total_time_s=result.total_time_s,
            total_cost=result.total_cost,

            nodes_explored=result.nodes_explored,
            execution_time_ms=result.execution_time_ms,

            path=[
                nodes[node_id]
                for node_id in result.node_ids
            ],

            edges=[
                RouteEdgeResponse(
                    edge_id=edge.edge_id,
                    from_node_id=edge.from_node_id,
                    to_node_id=edge.to_node_id,
                    distance_m=edge.distance_m,
                    estimated_time_s=edge.estimated_time_s,
                    connection_type=edge.connection_type,
                    accessible=edge.accessible
                )
                for edge in result.edges
            ],

            instructions=instructions
        )
