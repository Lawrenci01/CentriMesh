from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.enums import AlertSeverity, HazardType


class AlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    location: str
    message: str
    severity: AlertSeverity
    hazard_type: HazardType
    issued_at: datetime


class AlertList(BaseModel):
    items: list[AlertRead]
