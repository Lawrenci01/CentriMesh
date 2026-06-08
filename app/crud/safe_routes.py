import json
from typing import Any

from geoalchemy2.functions import ST_AsGeoJSON
from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import SafeRoute
from app.schemas.common import GeoPoint
from app.schemas.safe_route import SafeRouteRead


def _route_select() -> Select[tuple[SafeRoute, Any]]:
    return select(SafeRoute, ST_AsGeoJSON(SafeRoute.path).label("path_geojson"))


def _waypoints_from_geojson(path_geojson: str) -> list[GeoPoint]:
    payload = json.loads(path_geojson)
    coordinates = payload.get("coordinates", [])
    return [
        GeoPoint(latitude=latitude, longitude=longitude)
        for longitude, latitude in coordinates
    ]


def _to_read_model(route: SafeRoute, path_geojson: str) -> SafeRouteRead:
    return SafeRouteRead(
        id=route.id,
        label=route.label,
        distance_km=route.distance_km,
        estimated_minutes=route.estimated_minutes,
        risk_level=route.risk_level,
        waypoints=_waypoints_from_geojson(path_geojson),
    )


async def list_safe_routes(db: AsyncSession, limit: int = 20) -> list[SafeRouteRead]:
    result = await db.execute(
        _route_select().order_by(SafeRoute.risk_level.asc(), SafeRoute.created_at.desc()).limit(limit)
    )
    return [_to_read_model(route, path_geojson) for route, path_geojson in result.all()]


async def get_recommended_safe_route(db: AsyncSession) -> SafeRouteRead | None:
    result = await db.execute(
        _route_select().order_by(SafeRoute.risk_level.asc(), SafeRoute.created_at.desc()).limit(1)
    )
    row = result.one_or_none()
    if row is None:
        return None
    route, path_geojson = row
    return _to_read_model(route, path_geojson)
