
from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin


class Floor(TimestampMixin, Base):

    __tablename__ = "floors"

    __table_args__ = (
        UniqueConstraint(
            "building_id",
            "level",
            name="uq_building_floor_level"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    building_id: Mapped[int] = mapped_column(
        ForeignKey("buildings.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    level: Mapped[int] = mapped_column(nullable=False)

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    floor_plan_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    building: Mapped["Building"] = relationship(
        back_populates="floors"
    )

    facilities: Mapped[list["Facility"]] = relationship(
        back_populates="floor",
        passive_deletes="all"
    )

    nodes: Mapped[list["NavigationNode"]] = relationship(
        back_populates="floor",
        passive_deletes="all"
    )
