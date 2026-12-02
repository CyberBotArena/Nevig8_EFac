
from sqlalchemy import (
    String,
    Float,
    ForeignKey,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin


class NavigationNode(TimestampMixin, Base):

    __tablename__ = "navigation_nodes"

    __table_args__ = (
        CheckConstraint(
            "node_type IN ('entrance', 'corridor', "
            "'room', 'stairs', 'elevator', "
            "'junction', 'outdoor')",
            name="ck_node_type"
        ),
        CheckConstraint(
            "latitude BETWEEN -90 AND 90",
            name="ck_node_latitude"
        ),
        CheckConstraint(
            "longitude BETWEEN -180 AND 180",
            name="ck_node_longitude"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    floor_id: Mapped[int | None] = mapped_column(
        ForeignKey("floors.id", ondelete="RESTRICT"),
        nullable=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    node_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    x: Mapped[float] = mapped_column(Float, nullable=False)

    y: Mapped[float] = mapped_column(Float, nullable=False)

    z: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False
    )

    latitude: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    longitude: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    floor: Mapped["Floor | None"] = relationship(
        back_populates="nodes"
    )

    facilities: Mapped[list["Facility"]] = relationship(
        back_populates="node",
        passive_deletes="all"
    )
