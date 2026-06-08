from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.dashboard import DashboardStats
from app.services.dashboard_service import get_dashboard_stats

router = APIRouter()


@router.get("", response_model=DashboardStats)
async def read_dashboard_stats(
    db: AsyncSession = Depends(get_db),
) -> DashboardStats:
    return await get_dashboard_stats(db)


@router.get("/", response_model=DashboardStats, include_in_schema=False)
async def read_dashboard_stats_slash(
    db: AsyncSession = Depends(get_db),
) -> DashboardStats:
    return await read_dashboard_stats(db=db)
