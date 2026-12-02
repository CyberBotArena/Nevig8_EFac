
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import (
    QRCheckpoint,
    NavigationNode,
    Floor,
)


class CheckpointRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_code(
        self,
        code: str
    ) -> QRCheckpoint | None:

        statement = (
            select(QRCheckpoint)
            .options(
                joinedload(QRCheckpoint.node)
                .joinedload(NavigationNode.floor)
                .joinedload(Floor.building)
            )
            .where(QRCheckpoint.code == code)
        )

        return self.db.scalar(statement)

    def get_all_active(self) -> list[QRCheckpoint]:

        statement = (
            select(QRCheckpoint)
            .join(QRCheckpoint.node)
            .options(
                joinedload(QRCheckpoint.node)
                .joinedload(NavigationNode.floor)
                .joinedload(Floor.building)
            )
            .where(
                QRCheckpoint.is_active.is_(True),
                NavigationNode.floor_id.is_not(None)
            )
            .order_by(QRCheckpoint.code)
        )

        return list(
            self.db.scalars(statement).all()
        )
