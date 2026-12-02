
from sqlalchemy.orm import Session

from app.models import Facility, Asset

from app.repositories.discovery_repository import (
    DiscoveryRepository
)

from app.schemas.building import BuildingResponse
from app.schemas.facility import FacilityResponse
from app.schemas.asset import AssetResponse


class DiscoveryService:

    def __init__(self, db: Session):
        self.repository = DiscoveryRepository(db)

    def _facility_response(
        self,
        facility: Facility,
        active_qr_nodes: set[int]
    ) -> FacilityResponse:

        floor = facility.floor
        building = floor.building

        navigable = facility.node_id is not None

        return FacilityResponse(
            id=facility.id,
            name=facility.name,
            facility_type=facility.facility_type,
            room_code=facility.room_code,
            department=facility.department,
            description=facility.description,

            building_id=building.id,
            building_name=building.name,

            floor_id=floor.id,
            floor_name=floor.name,
            floor_level=floor.level,

            node_id=facility.node_id,

            navigation_available=navigable,

            arrival_confirmation_available=(
                navigable
                and facility.node_id in active_qr_nodes
            )
        )

    def _asset_response(
        self,
        asset: Asset,
        active_qr_nodes: set[int]
    ) -> AssetResponse:

        facility = None

        if asset.facility is not None:

            facility = self._facility_response(
                asset.facility,
                active_qr_nodes
            )

        return AssetResponse(
            id=asset.id,
            name=asset.name,
            asset_type=asset.asset_type,
            category=asset.category,
            description=asset.description,
            resource_url=asset.resource_url,

            facility=facility,

            navigation_available=(
                facility is not None
                and facility.navigation_available
            ),

            arrival_confirmation_available=(
                facility is not None
                and facility.arrival_confirmation_available
            )
        )

    def list_buildings(self):

        return [
            BuildingResponse.model_validate(building)
            for building in self.repository.list_buildings()
        ]

    def list_facilities(self, **filters):

        facilities = self.repository.list_facilities(
            **filters
        )

        node_ids = {
            facility.node_id
            for facility in facilities
            if facility.node_id is not None
        }

        active_qr_nodes = (
            self.repository.get_active_qr_node_ids(
                node_ids
            )
        )

        return [
            self._facility_response(
                facility,
                active_qr_nodes
            )
            for facility in facilities
        ]

    def get_facility(self, facility_id: int):

        facility = self.repository.get_facility(
            facility_id
        )

        if facility is None:
            return None

        active_qr_nodes = (
            self.repository.get_active_qr_node_ids(
                {facility.node_id}
                if facility.node_id is not None
                else set()
            )
        )

        return self._facility_response(
            facility,
            active_qr_nodes
        )

    def list_assets(self, **filters):

        assets = self.repository.list_assets(
            **filters
        )

        node_ids = {
            asset.facility.node_id
            for asset in assets
            if asset.facility is not None
            and asset.facility.node_id is not None
        }

        active_qr_nodes = (
            self.repository.get_active_qr_node_ids(
                node_ids
            )
        )

        return [
            self._asset_response(
                asset,
                active_qr_nodes
            )
            for asset in assets
        ]

    def get_asset(self, asset_id: int):

        asset = self.repository.get_asset(asset_id)

        if asset is None:
            return None

        node_ids = set()

        if (
            asset.facility is not None
            and asset.facility.node_id is not None
        ):
            node_ids.add(asset.facility.node_id)

        active_qr_nodes = (
            self.repository.get_active_qr_node_ids(
                node_ids
            )
        )

        return self._asset_response(
            asset,
            active_qr_nodes
        )
