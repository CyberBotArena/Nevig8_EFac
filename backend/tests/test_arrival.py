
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

    assert facilities

    return facilities[0]["id"]


@pytest.fixture
def printer_id():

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

    return assets[0]["id"]


def test_correct_facility_arrival(lecture_hall_id):

    response = client.post(
        "/api/v1/routes/verify-arrival",
        json={
            "destination_type": "facility",
            "destination_id": lecture_hall_id,
            "scanned_checkpoint_code":
                "INDOOR01-F1-F02"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["arrived"] is True

    assert data["expected_node_id"] == (
        data["scanned_node_id"]
    )

    assert data["expected_facility_name"] == (
        "Lecture Hall"
    )


def test_wrong_facility_arrival(lecture_hall_id):

    response = client.post(
        "/api/v1/routes/verify-arrival",
        json={
            "destination_type": "facility",
            "destination_id": lecture_hall_id,
            "scanned_checkpoint_code":
                "INDOOR01-F1-F01"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["arrived"] is False

    assert data["expected_node_id"] != (
        data["scanned_node_id"]
    )


def test_correct_asset_arrival(printer_id):

    response = client.post(
        "/api/v1/routes/verify-arrival",
        json={
            "destination_type": "asset",
            "destination_id": printer_id,
            "scanned_checkpoint_code":
                "INDOOR01-GF-G02"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["arrived"] is True

    assert data["destination_name"] == "3D Printer"

    assert data["expected_facility_name"] == (
        "Engineering Workshop"
    )


def test_wrong_asset_arrival(printer_id):

    response = client.post(
        "/api/v1/routes/verify-arrival",
        json={
            "destination_type": "asset",
            "destination_id": printer_id,
            "scanned_checkpoint_code":
                "INDOOR01-F1-F01"
        }
    )

    assert response.status_code == 200

    assert response.json()["arrived"] is False


def test_invalid_arrival_checkpoint(lecture_hall_id):

    response = client.post(
        "/api/v1/routes/verify-arrival",
        json={
            "destination_type": "facility",
            "destination_id": lecture_hall_id,
            "scanned_checkpoint_code": "INVALID"
        }
    )

    assert response.status_code == 404


def test_invalid_arrival_destination():

    response = client.post(
        "/api/v1/routes/verify-arrival",
        json={
            "destination_type": "facility",
            "destination_id": 2147483647,
            "scanned_checkpoint_code":
                "INDOOR01-F1-F02"
        }
    )

    assert response.status_code == 404


def test_invalid_destination_type():

    response = client.post(
        "/api/v1/routes/verify-arrival",
        json={
            "destination_type": "invalid",
            "destination_id": 1,
            "scanned_checkpoint_code":
                "INDOOR01-F1-F02"
        }
    )

    assert response.status_code == 422


def test_empty_checkpoint_code(lecture_hall_id):

    response = client.post(
        "/api/v1/routes/verify-arrival",
        json={
            "destination_type": "facility",
            "destination_id": lecture_hall_id,
            "scanned_checkpoint_code": ""
        }
    )

    assert response.status_code == 422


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
        "/api/v1/routes/verify-arrival",
        json={
            "destination_type": "asset",
            "destination_id": assets[0]["id"],
            "scanned_checkpoint_code":
                "INDOOR01-GF-ENT"
        }
    )

    assert response.status_code == 409
