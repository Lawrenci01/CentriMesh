from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.models.enums import UserRole
from app.schemas.auth import RegisterRequest


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(select(User).where(User.email == email.lower().strip()))
    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    register_in: RegisterRequest,
    hashed_password: str,
) -> User:
    user = User(
        email=register_in.email.lower().strip(),
        hashed_password=hashed_password,
        full_name=f"{register_in.first_name.strip()} {register_in.last_name.strip()}",
        role=UserRole.citizen,
        region=register_in.address.strip(),
    )
    db.add(user)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise

    await db.refresh(user)
    return user
