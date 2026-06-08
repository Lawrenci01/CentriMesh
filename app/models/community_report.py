import uuid
from datetime import datetime

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, DateTime, Enum, Float, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base_class import Base
from app.models.enums import HazardType


class CommunityReport(Base):
    __tablename__ = "community_reports"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    source_channel: Mapped[str] = mapped_column(String(40), default="sms", nullable=False)
    hazard_type: Mapped[HazardType] = mapped_column(Enum(HazardType, name="hazard_type"), nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0, nullable=False)
    validated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    location_label: Mapped[str | None] = mapped_column(String(255))
    location: Mapped[str | None] = mapped_column(Geometry(geometry_type="POINT", srid=4326, spatial_index=True))
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
