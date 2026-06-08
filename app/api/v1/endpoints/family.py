from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.family import list_family_members
from app.db.session import get_db
from app.schemas.family import FamilyMemberList

router = APIRouter()


@router.get("/members", response_model=FamilyMemberList)
async def read_family_members(
    db: AsyncSession = Depends(get_db),
) -> FamilyMemberList:
    members = await list_family_members(db)
    return FamilyMemberList(items=members)
