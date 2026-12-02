
import heapq

from math import inf, isfinite
from time import perf_counter

from app.algorithms.graph import (
    Graph,
    GraphEdge,
    RouteResult,
    RoutingMetric,
)


def dijkstra(
    graph: Graph,
    start_node_id: int,
    destination_node_id: int,
    metric: RoutingMetric = "distance",
    stair_free: bool = False
) -> RouteResult | None:

    started_at = perf_counter()

    if metric not in ("distance", "time"):
        raise ValueError("Invalid routing metric")

    if start_node_id not in graph:
        raise ValueError("Starting node does not exist")

    if destination_node_id not in graph:
        raise ValueError("Destination node does not exist")

    # Validate weights before searching
    for edges in graph.values():
        for edge in edges:

            if (
                not isfinite(edge.distance_m)
                or not isfinite(edge.estimated_time_s)
                or edge.distance_m < 0
                or edge.estimated_time_s < 0
            ):
                raise ValueError("Invalid edge weight")

    distances = {
        start_node_id: 0.0
    }

    previous_edges: dict[int, GraphEdge] = {}

    visited: set[int] = set()

    priority_queue = [
        (0.0, start_node_id)
    ]

    while priority_queue:

        current_cost, current_node = (
            heapq.heappop(priority_queue)
        )

        if current_node in visited:
            continue

        visited.add(current_node)

        if current_node == destination_node_id:
            break

        for edge in graph[current_node]:

            if stair_free and (
                not edge.accessible
                or edge.connection_type == "stairs"
            ):
                continue

            neighbour = edge.to_node_id

            if neighbour in visited:
                continue

            new_cost = (
                current_cost
                + edge.weight(metric)
            )

            if new_cost < distances.get(
                neighbour, inf
            ):

                distances[neighbour] = new_cost

                previous_edges[neighbour] = edge

                heapq.heappush(
                    priority_queue,
                    (new_cost, neighbour)
                )

    # No valid route exists
    if destination_node_id not in visited:
        return None

    # Reconstruct the route
    node_ids = [destination_node_id]

    route_edges: list[GraphEdge] = []

    current_node = destination_node_id

    while current_node != start_node_id:

        edge = previous_edges[current_node]

        route_edges.append(edge)

        current_node = edge.from_node_id

        node_ids.append(current_node)

    node_ids.reverse()
    route_edges.reverse()

    total_distance = sum(
        edge.distance_m
        for edge in route_edges
    )

    total_time = sum(
        edge.estimated_time_s
        for edge in route_edges
    )

    execution_time = (
        perf_counter() - started_at
    ) * 1000

    return RouteResult(
        node_ids=node_ids,
        edges=route_edges,
        total_distance_m=total_distance,
        total_time_s=total_time,
        total_cost=distances[destination_node_id],
        nodes_explored=len(visited),
        execution_time_ms=execution_time
    )
