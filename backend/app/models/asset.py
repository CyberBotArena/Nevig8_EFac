
from sqlalchemy import ForeignKey, String, Text, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin


class Asset(TimestampMixin, Base):

    __tablename__ = "assets"

    __table_args__ = (
        CheckConstraint(
            "asset_type IN ('physical', 'digital')",
            name="ck_asset_type"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    facility_id: Mapped[int | None] = mapped_column(
        ForeignKey("facilities.id", ondelete="RESTRICT"),
        nullable=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        index=True
    )

    asset_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    category: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    resource_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    facility: Mapped["Facility | None"] = relationship(
        back_populates="assets"
    )
