from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.safe_routes import get_recommended_safe_route, list_safe_routes
from app.db.session import get_db
from app.schemas.safe_route import SafeRouteList, SafeRouteRead

router = APIRouter()


@router.get("", response_model=SafeRouteRead)
async def read_safe_route(
    origin_lat: float | None = None,
    origin_lng: float | None = None,
    destination_lat: float | None = None,
    destination_lng: float | None = None,
    db: AsyncSession = Depends(get_db),
) -> SafeRouteRead:
    route = await get_recommended_safe_route(db)
    if route is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No safe route is available.",
        )
    return route


@router.get("/", response_model=SafeRouteRead, include_in_schema=False)
async def read_safe_route_slash(
    origin_lat: float | None = None,
    origin_lng: float | None = None,
    destination_lat: float | None = None,
    destination_lng: float | None = None,
    db: AsyncSession = Depends(get_db),
) -> SafeRouteRead:
    return await read_safe_route(
        origin_lat=origin_lat,
        origin_lng=origin_lng,
        destination_lat=destination_lat,
        destination_lng=destination_lng,
        db=db,
    )


@router.get("/items", response_model=SafeRouteList)
async def read_safe_routes(
    db: AsyncSession = Depends(get_db),
) -> SafeRouteList:
    routes = await list_safe_routes(db)
    return SafeRouteList(items=routes)
