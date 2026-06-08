from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Alert


async def list_alerts(db: AsyncSession, skip: int = 0, limit: int = 100) -> list[Alert]:
    result = await db.execute(
        select(Alert).order_by(Alert.issued_at.desc()).offset(skip).limit(limit)
    )
    return list(result.scalars().all())
