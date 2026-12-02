
from sqlalchemy import (
    ForeignKey,
    Float,
    String,
    Boolean,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin


class NavigationEdge(TimestampMixin, Base):

    __tablename__ = "navigation_edges"

    __table_args__ = (
        CheckConstraint(
            "distance_m > 0",
            name="ck_edge_distance"
        ),
        CheckConstraint(
            "estimated_time_s > 0",
            name="ck_edge_time"
        ),
        CheckConstraint(
            "from_node_id != to_node_id",
            name="ck_edge_different_nodes"
        ),
        CheckConstraint(
            "connection_type IN ('walkway', 'corridor', "
            "'door', 'stairs', 'elevator', 'ramp')",
            name="ck_edge_connection_type"
        ),
        CheckConstraint(
            "connection_type != 'stairs' OR accessible = false",
            name="ck_stairs_accessibility"
        ),
        UniqueConstraint(
            "from_node_id",
            "to_node_id",
            "connection_type",
            name="uq_navigation_connection"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    from_node_id: Mapped[int] = mapped_column(
        ForeignKey("navigation_nodes.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    to_node_id: Mapped[int] = mapped_column(
        ForeignKey("navigation_nodes.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    distance_m: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    estimated_time_s: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    connection_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    accessible: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    is_open: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    bidirectional: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    from_node: Mapped["NavigationNode"] = relationship(
        foreign_keys=[from_node_id]
    )

    to_node: Mapped["NavigationNode"] = relationship(
        foreign_keys=[to_node_id]
    )
