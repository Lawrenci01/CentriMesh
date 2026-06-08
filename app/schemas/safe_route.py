from uuid import UUID

from pydantic import BaseModel

from app.schemas.common import GeoPoint


class SafeRouteRead(BaseModel):
    id: UUID
    label: str
    distance_km: float
    estimated_minutes: int
    risk_level: str
    waypoints: list[GeoPoint]


class SafeRouteList(BaseModel):
    items: list[SafeRouteRead]
