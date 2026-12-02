
from sqlalchemy.orm import Session

from app.algorithms.graph import Graph, GraphEdge

from app.repositories.graph_repository import (
    GraphRepository
)


class GraphService:

    def __init__(self, db: Session):
        self.repository = GraphRepository(db)

    def build_graph(self) -> Graph:

        nodes = self.repository.get_indoor_nodes()

        edges = self.repository.get_open_edges()

        graph: Graph = {
            node.id: []
            for node in nodes
        }

        for edge in edges:

            if (
                edge.from_node_id not in graph
                or edge.to_node_id not in graph
            ):
                continue

            forward_edge = GraphEdge(
                edge_id=edge.id,
                from_node_id=edge.from_node_id,
                to_node_id=edge.to_node_id,
                distance_m=edge.distance_m,
                estimated_time_s=edge.estimated_time_s,
                connection_type=edge.connection_type,
                accessible=edge.accessible
            )

            graph[edge.from_node_id].append(
                forward_edge
            )

            if edge.bidirectional:

                reverse_edge = GraphEdge(
                    edge_id=edge.id,
                    from_node_id=edge.to_node_id,
                    to_node_id=edge.from_node_id,
                    distance_m=edge.distance_m,
                    estimated_time_s=edge.estimated_time_s,
                    connection_type=edge.connection_type,
                    accessible=edge.accessible
                )

                graph[edge.to_node_id].append(
                    reverse_edge
                )

        return graph
