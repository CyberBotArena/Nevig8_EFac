
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    NavigationNode,
    NavigationEdge,
)


class GraphRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_indoor_nodes(self):

        statement = (
            select(NavigationNode)
            .where(
                NavigationNode.floor_id.is_not(None)
            )
            .order_by(NavigationNode.id)
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_open_edges(self):

        statement = (
            select(NavigationEdge)
            .where(
                NavigationEdge.is_open.is_(True)
            )
            .order_by(NavigationEdge.id)
        )

        return list(
            self.db.scalars(statement).all()
        )
