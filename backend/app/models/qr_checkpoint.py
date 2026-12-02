
from sqlalchemy import (
    String,
    Boolean,
    ForeignKey
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.database import Base
from app.models.mixins import TimestampMixin


class QRCheckpoint(TimestampMixin, Base):

    __tablename__ = "qr_checkpoints"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    node_id: Mapped[int] = mapped_column(
        ForeignKey(
            "navigation_nodes.id",
            ondelete="RESTRICT"
        ),
        nullable=False,
        index=True
    )

    code: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    label: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    node: Mapped["NavigationNode"] = relationship()
