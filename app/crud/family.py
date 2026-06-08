from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import FamilyMember, User


async def list_family_members(
    db: AsyncSession,
    user_email: str = "user123@gmail.com",
) -> list[FamilyMember]:
    result = await db.execute(
        select(FamilyMember)
        .join(User)
        .where(User.email == user_email)
        .order_by(FamilyMember.updated_at.desc())
    )
    return list(result.scalars().all())
