import uuid
from datetime import datetime

from geoalchemy2 import Geometry
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base
from app.models.enums import HazardType, RescueStatus


class RescueRequest(Base):
    __tablename__ = "rescue_requests"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    emergency_type: Mapped[HazardType] = mapped_column(Enum(HazardType, name="hazard_type"), nullable=False)
    people_needing_help: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[RescueStatus] = mapped_column(
        Enum(RescueStatus, name="rescue_status"),
        default=RescueStatus.pending,
        nullable=False,
    )
    location_label: Mapped[str | None] = mapped_column(String(255))
    location: Mapped[str | None] = mapped_column(Geometry(geometry_type="POINT", srid=4326, spatial_index=True))
    photo_url: Mapped[str | None] = mapped_column(String(500))
    priority_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    user = relationship("User", back_populates="rescue_requests")
