
import pytest

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


@pytest.fixture
def lecture_hall_id():

    response = client.get(
        "/api/v1/facilities",
        params={"search": "Lecture Hall"}
    )

    assert response.status_code == 200

    facilities = [
        facility
        for facility in response.json()
        if facility["name"] == "Lecture Hall"
        and facility["building_name"]
        == "Demo Engineering Building"
    ]

    assert facilities, "Indoor seed data not found"

    return facilities[0]["id"]


def test_facility_route(lecture_hall_id):

    response = client.post(
        "/api/v1/routes",
        json={
            "start_checkpoint_code": "INDOOR01-GF-ENT",
            "destination_type": "facility",
            "destination_id": lecture_hall_id,
            "metric": "distance",
            "stair_free": False
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["algorithm"] == "dijkstra"

    assert data["destination"]["facility_name"] == (
        "Lecture Hall"
    )

    assert data["total_distance_m"] == pytest.approx(44)

    assert data["total_time_s"] == pytest.approx(69)

    assert len(data["path"]) > 1

    assert len(data["edges"]) == len(data["path"]) - 1

    assert len(data["instructions"]) == len(data["edges"])

    assert data["path"][0]["node_id"] == (
        data["start"]["node_id"]
    )


def test_fastest_route(lecture_hall_id):

    response = client.post(
        "/api/v1/routes",
        json={
            "start_checkpoint_code": "INDOOR01-GF-ENT",
            "destination_type": "facility",
            "destination_id": lecture_hall_id,
            "metric": "time"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_time_s"] == pytest.approx(54)

    assert any(
        edge["connection_type"] == "stairs"
        for edge in data["edges"]
    )


def test_stair_free_route(lecture_hall_id):

    response = client.post(
        "/api/v1/routes",
        json={
            "start_checkpoint_code": "INDOOR01-GF-ENT",
            "destination_type": "facility",
            "destination_id": lecture_hall_id,
            "stair_free": True
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert all(
        edge["accessible"]
        and edge["connection_type"] != "stairs"
        for edge in data["edges"]
    )


def test_invalid_checkpoint(lecture_hall_id):

    response = client.post(
        "/api/v1/routes",
        json={
            "start_checkpoint_code": "INVALID",
            "destination_type": "facility",
            "destination_id": lecture_hall_id
        }
    )

    assert response.status_code == 404


def test_invalid_destination():

    response = client.post(
        "/api/v1/routes",
        json={
            "start_checkpoint_code": "INDOOR01-GF-ENT",
            "destination_type": "facility",
            "destination_id": 2147483647
        }
    )

    assert response.status_code == 404


def test_invalid_metric(lecture_hall_id):

    response = client.post(
        "/api/v1/routes",
        json={
            "start_checkpoint_code": "INDOOR01-GF-ENT",
            "destination_type": "facility",
            "destination_id": lecture_hall_id,
            "metric": "invalid"
        }
    )

    assert response.status_code == 422


def test_asset_route():

    response = client.get(
        "/api/v1/assets",
        params={"search": "3D Printer"}
    )

    assert response.status_code == 200

    assets = [
        asset
        for asset in response.json()
        if asset["name"] == "3D Printer"
        and asset["facility"] is not None
        and asset["facility"]["building_name"]
        == "Demo Engineering Building"
    ]

    assert assets

    response = client.post(
        "/api/v1/routes",
        json={
            "start_checkpoint_code": "INDOOR01-GF-ENT",
            "destination_type": "asset",
            "destination_id": assets[0]["id"]
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["destination"]["destination_name"] == (
        "3D Printer"
    )

    assert data["destination"]["facility_name"] == (
        "Engineering Workshop"
    )


def test_digital_asset_without_location():

    response = client.get(
        "/api/v1/assets",
        params={"search": "Student Handbook"}
    )

    assert response.status_code == 200

    assets = [
        asset
        for asset in response.json()
        if asset["name"] == "Student Handbook"
        and asset["facility"] is None
    ]

    assert assets

    response = client.post(
        "/api/v1/routes",
        json={
            "start_checkpoint_code": "INDOOR01-GF-ENT",
            "destination_type": "asset",
            "destination_id": assets[0]["id"]
        }
    )

    assert response.status_code == 409
