
from sqlalchemy import select, or_
from sqlalchemy.orm import Session, joinedload

from app.models import (
    Building,
    Floor,
    Facility,
    Asset,
    QRCheckpoint,
)


class DiscoveryRepository:

    def __init__(self, db: Session):
        self.db = db

    # -------------------------
    # BUILDINGS
    # -------------------------

    def list_buildings(self):

        statement = (
            select(Building)
            .order_by(Building.name)
        )

        return list(
            self.db.scalars(statement).all()
        )

    # -------------------------
    # FACILITIES
    # -------------------------

    def list_facilities(
        self,
        search=None,
        building_id=None,
        floor_id=None,
        facility_type=None,
        limit=50,
        offset=0
    ):

        statement = (
            select(Facility)
            .join(Facility.floor)
            .options(
                joinedload(Facility.floor)
                .joinedload(Floor.building)
            )
        )

        if search:
            pattern = f"%{search}%"

            statement = statement.where(
                or_(
                    Facility.name.ilike(pattern),
                    Facility.room_code.ilike(pattern),
                    Facility.department.ilike(pattern),
                    Facility.description.ilike(pattern)
                )
            )

        if building_id is not None:
            statement = statement.where(
                Floor.building_id == building_id
            )

        if floor_id is not None:
            statement = statement.where(
                Facility.floor_id == floor_id
            )

        if facility_type:
            statement = statement.where(
                Facility.facility_type == facility_type
            )

        statement = (
            statement
            .order_by(Facility.name, Facility.id)
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_facility(self, facility_id: int):

        statement = (
            select(Facility)
            .options(
                joinedload(Facility.floor)
                .joinedload(Floor.building)
            )
            .where(Facility.id == facility_id)
        )

        return self.db.scalar(statement)

    # -------------------------
    # ASSETS
    # -------------------------

    def list_assets(
        self,
        search=None,
        asset_type=None,
        category=None,
        facility_id=None,
        limit=50,
        offset=0
    ):

        statement = (
            select(Asset)
            .options(
                joinedload(Asset.facility)
                .joinedload(Facility.floor)
                .joinedload(Floor.building)
            )
        )

        if search:
            pattern = f"%{search}%"

            statement = statement.where(
                or_(
                    Asset.name.ilike(pattern),
                    Asset.category.ilike(pattern),
                    Asset.description.ilike(pattern)
                )
            )

        if asset_type:
            statement = statement.where(
                Asset.asset_type == asset_type
            )

        if category:
            statement = statement.where(
                Asset.category.ilike(category)
            )

        if facility_id is not None:
            statement = statement.where(
                Asset.facility_id == facility_id
            )

        statement = (
            statement
            .order_by(Asset.name, Asset.id)
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_asset(self, asset_id: int):

        statement = (
            select(Asset)
            .options(
                joinedload(Asset.facility)
                .joinedload(Facility.floor)
                .joinedload(Floor.building)
            )
            .where(Asset.id == asset_id)
        )

        return self.db.scalar(statement)

    # -------------------------
    # ACTIVE QR LOCATIONS
    # -------------------------

    def get_active_qr_node_ids(self, node_ids):

        if not node_ids:
            return set()

        statement = (
            select(QRCheckpoint.node_id)
            .where(
                QRCheckpoint.is_active.is_(True),
                QRCheckpoint.node_id.in_(node_ids)
            )
        )

        return set(
            self.db.scalars(statement).all()
        )
