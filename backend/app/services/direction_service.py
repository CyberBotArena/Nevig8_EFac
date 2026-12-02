
from app.algorithms.graph import RouteResult

from app.schemas.route import (
    RouteNodeResponse,
    NavigationInstruction,
)


class DirectionService:

    @staticmethod
    def generate(
        result: RouteResult,
        nodes: dict[int, RouteNodeResponse]
    ) -> list[NavigationInstruction]:

        instructions = []

        for index, edge in enumerate(
            result.edges, start=1
        ):

            source = nodes[edge.from_node_id]

            target = nodes[edge.to_node_id]

            if source.floor_id != target.floor_id:

                if edge.connection_type == "stairs":

                    message = (
                        f"Take the stairs to "
                        f"{target.floor_name}."
                    )

                elif edge.connection_type == "elevator":

                    message = (
                        f"Take the elevator to "
                        f"{target.floor_name}."
                    )

                elif edge.connection_type == "ramp":

                    message = (
                        f"Follow the ramp to "
                        f"{target.floor_name}."
                    )

                else:

                    message = (
                        f"Proceed to {target.name} "
                        f"on {target.floor_name}."
                    )

            else:

                message = (
                    f"Proceed {edge.distance_m:g} metres "
                    f"towards {target.name}."
                )

            instructions.append(
                NavigationInstruction(
                    step=index,
                    instruction=message,

                    from_node_id=source.node_id,
                    to_node_id=target.node_id,

                    floor_id=source.floor_id,
                    target_floor_id=target.floor_id,

                    distance_m=edge.distance_m,
                    estimated_time_s=edge.estimated_time_s
                )
            )

        return instructions
