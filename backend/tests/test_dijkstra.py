
import pytest

from app.algorithms.dijkstra import dijkstra
from app.algorithms.graph import GraphEdge


def make_edge(
    start,
    end,
    distance,
    time,
    kind="corridor",
    accessible=True
):

    return GraphEdge(
        edge_id=start * 100 + end,
        from_node_id=start,
        to_node_id=end,
        distance_m=distance,
        estimated_time_s=time,
        connection_type=kind,
        accessible=accessible
    )


@pytest.fixture
def sample_graph():

    return {
        1: [
            make_edge(1, 2, 5, 10),
            make_edge(1, 3, 8, 3)
        ],
        2: [
            make_edge(
                2, 4, 5, 10,
                "stairs", False
            )
        ],
        3: [
            make_edge(
                3, 4, 8, 3,
                "elevator", True
            )
        ],
        4: [],
        5: []
    }


def test_shortest_distance(sample_graph):

    result = dijkstra(
        sample_graph, 1, 4,
        metric="distance"
    )

    assert result is not None
    assert result.node_ids == [1, 2, 4]
    assert result.total_distance_m == 10
    assert result.total_time_s == 20


def test_fastest_time(sample_graph):

    result = dijkstra(
        sample_graph, 1, 4,
        metric="time"
    )

    assert result is not None
    assert result.node_ids == [1, 3, 4]
    assert result.total_time_s == 6
    assert result.total_distance_m == 16


def test_stair_free_route(sample_graph):

    result = dijkstra(
        sample_graph, 1, 4,
        stair_free=True
    )

    assert result is not None
    assert result.node_ids == [1, 3, 4]

    assert all(
        edge.accessible
        and edge.connection_type != "stairs"
        for edge in result.edges
    )


def test_no_route(sample_graph):

    result = dijkstra(
        sample_graph, 1, 5
    )

    assert result is None


def test_same_start_and_destination(sample_graph):

    result = dijkstra(
        sample_graph, 1, 1
    )

    assert result is not None
    assert result.node_ids == [1]
    assert result.total_distance_m == 0
    assert result.total_time_s == 0


def test_one_way_connection(sample_graph):

    result = dijkstra(
        sample_graph, 4, 1
    )

    assert result is None


def test_invalid_start_node(sample_graph):

    with pytest.raises(ValueError):
        dijkstra(sample_graph, 999, 4)


def test_invalid_destination_node(sample_graph):

    with pytest.raises(ValueError):
        dijkstra(sample_graph, 1, 999)


def test_negative_weight():

    graph = {
        1: [make_edge(1, 2, -5, 3)],
        2: []
    }

    with pytest.raises(ValueError):
        dijkstra(graph, 1, 2)


def test_closed_connection_excluded(sample_graph):

    sample_graph[2] = []

    result = dijkstra(
        sample_graph, 1, 4
    )

    assert result is not None
    assert result.node_ids == [1, 3, 4]


def test_no_stair_free_route():

    graph = {
        1: [
            make_edge(
                1, 2, 5, 5,
                "stairs", False
            )
        ],
        2: []
    }

    assert dijkstra(
        graph, 1, 2,
        stair_free=True
    ) is None
