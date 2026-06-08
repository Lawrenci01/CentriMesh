from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import HazardType, RescueStatus


class RescueRequestCreate(BaseModel):
    id: UUID | None = None
    emergency_type: HazardType
    people_needing_help: int = Field(default=1, ge=1)
    description: str
    status: RescueStatus = RescueStatus.pending
    created_at: datetime | None = None
    photo_url: str | None = None


class RescueRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    emergency_type: HazardType
    people_needing_help: int
    description: str
    status: RescueStatus
    created_at: datetime
    photo_url: str | None = None


class RescueRequestList(BaseModel):
    items: list[RescueRequestRead]
