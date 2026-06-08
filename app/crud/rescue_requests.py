from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RescueRequest
from app.schemas.rescue_request import RescueRequestCreate


async def list_rescue_requests(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
) -> list[RescueRequest]:
    result = await db.execute(
        select(RescueRequest)
        .order_by(RescueRequest.priority_score.desc(), RescueRequest.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def create_rescue_request(
    db: AsyncSession,
    request_in: RescueRequestCreate,
) -> RescueRequest:
    values = request_in.model_dump(exclude_none=True)
    request = RescueRequest(**values, priority_score=0)

    db.add(request)
    await db.commit()
    await db.refresh(request)
    return request
