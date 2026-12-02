
from dataclasses import dataclass
from typing import Literal


RoutingMetric = Literal["distance", "time"]


@dataclass(frozen=True)
class GraphEdge:

    edge_id: int
    from_node_id: int
    to_node_id: int

    distance_m: float
    estimated_time_s: float

    connection_type: str
    accessible: bool

    def weight(self, metric: RoutingMetric) -> float:

        if metric == "time":
            return self.estimated_time_s

        return self.distance_m


Graph = dict[int, list[GraphEdge]]


@dataclass
class RouteResult:

    node_ids: list[int]
    edges: list[GraphEdge]

    total_distance_m: float
    total_time_s: float
    total_cost: float

    nodes_explored: int
    execution_time_ms: float
