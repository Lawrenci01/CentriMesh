from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.alerts import list_alerts
from app.db.session import get_db
from app.schemas.alert import AlertList

router = APIRouter()


@router.get("", response_model=AlertList)
async def read_alerts(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> AlertList:
    alerts = await list_alerts(db=db, skip=skip, limit=limit)
    return AlertList(items=alerts)


@router.get("/", response_model=AlertList, include_in_schema=False)
async def read_alerts_slash(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> AlertList:
    return await read_alerts(skip=skip, limit=limit, db=db)
