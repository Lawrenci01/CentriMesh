from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.rescue_requests import create_rescue_request, list_rescue_requests
from app.db.session import get_db
from app.schemas.rescue_request import (
    RescueRequestCreate,
    RescueRequestList,
    RescueRequestRead,
)

router = APIRouter()


@router.get("", response_model=RescueRequestList)
async def read_rescue_requests(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> RescueRequestList:
    requests = await list_rescue_requests(db=db, skip=skip, limit=limit)
    return RescueRequestList(items=requests)


@router.get("/", response_model=RescueRequestList, include_in_schema=False)
async def read_rescue_requests_slash(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
) -> RescueRequestList:
    return await read_rescue_requests(skip=skip, limit=limit, db=db)


@router.post("", response_model=RescueRequestRead, status_code=status.HTTP_201_CREATED)
async def create_request(
    request_in: RescueRequestCreate,
    db: AsyncSession = Depends(get_db),
) -> RescueRequestRead:
    try:
        return await create_rescue_request(db=db, request_in=request_in)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to create rescue request.",
        ) from exc


@router.post("/", response_model=RescueRequestRead, status_code=status.HTTP_201_CREATED, include_in_schema=False)
async def create_request_slash(
    request_in: RescueRequestCreate,
    db: AsyncSession = Depends(get_db),
) -> RescueRequestRead:
    return await create_request(request_in=request_in, db=db)
