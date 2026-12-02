
from sqlalchemy import select

from app.database import SessionLocal

from app.models import (
    QRCheckpoint,
    Facility,
    NavigationNode
)

from app.algorithms.dijkstra import dijkstra

from app.services.graph_service import GraphService


def test_routing():

    with SessionLocal() as db:

        start = db.scalar(
            select(QRCheckpoint)
            .where(
                QRCheckpoint.code ==
                "INDOOR01-GF-ENT",
                QRCheckpoint.is_active.is_(True)
            )
        )

        destination_checkpoint = db.scalar(
            select(QRCheckpoint)
            .where(
                QRCheckpoint.code ==
                "INDOOR01-F1-F02"
            )
        )

        if start is None:
            print("Starting checkpoint not found")
            return

        if destination_checkpoint is None:
            print("Destination checkpoint not found")
            return

        destination = db.scalar(
            select(Facility)
            .where(
                Facility.node_id ==
                destination_checkpoint.node_id
            )
        )

        if destination is None:
            print("Destination facility not found")
            return

        graph = GraphService(db).build_graph()

        node_names = {
            node.id: node.name
            for node in db.scalars(
                select(NavigationNode)
            ).all()
        }

        print("Starting location:", start.label)
        print("Destination:", destination.name)

        print("Graph nodes:", len(graph))

        print(
            "Directed connections:",
            sum(len(edges) for edges in graph.values())
        )

        scenarios = [
            ("Shortest distance", "distance", False),
            ("Fastest time", "time", False),
            ("Stair-free", "distance", True)
        ]

        for label, metric, stair_free in scenarios:

            print("\n" + "=" * 40)
            print(label)
            print("=" * 40)

            result = dijkstra(
                graph=graph,
                start_node_id=start.node_id,
                destination_node_id=destination.node_id,
                metric=metric,
                stair_free=stair_free
            )

            if result is None:
                print("No route available")
                continue

            for index, node_id in enumerate(
                result.node_ids, start=1
            ):

                print(
                    f"{index}. {node_names[node_id]}"
                )

            print(
                "Distance:",
                result.total_distance_m,
                "metres"
            )

            print(
                "Estimated time:",
                result.total_time_s,
                "seconds"
            )

            print(
                "Nodes explored:",
                result.nodes_explored
            )

            print(
                "Execution time:",
                f"{result.execution_time_ms:.4f} ms"
            )


if __name__ == "__main__":
    test_routing()
