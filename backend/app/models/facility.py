
from sqlalchemy import ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin


class Facility(TimestampMixin, Base):

    __tablename__ = "facilities"

    __table_args__ = (
        UniqueConstraint(
            "floor_id",
            "room_code",
            name="uq_floor_room_code"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    floor_id: Mapped[int] = mapped_column(
        ForeignKey("floors.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    node_id: Mapped[int | None] = mapped_column(
        ForeignKey("navigation_nodes.id", ondelete="RESTRICT"),
        nullable=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True
    )

    facility_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True
    )

    room_code: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    department: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
        index=True
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    floor: Mapped["Floor"] = relationship(
        back_populates="facilities"
    )

    node: Mapped["NavigationNode | None"] = relationship(
        back_populates="facilities"
    )

    assets: Mapped[list["Asset"]] = relationship(
        back_populates="facility",
        passive_deletes="all"
    )
