from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class FamilyMemberRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    relationship: str
    status: str
    updated_at: datetime
    avatar_url: str | None = None


class FamilyMemberList(BaseModel):
    items: list[FamilyMemberRead]
