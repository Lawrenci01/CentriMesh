from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash, verify_password
from app.crud.users import create_user, get_user_by_email
from app.db.session import get_db
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
    UserRead,
)

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
async def login(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> LoginResponse:
    credentials = await _read_credentials(request)
    user = await get_user_by_email(db, credentials.email)

    if user is not None and _valid_password(user.hashed_password, credentials.email, credentials.password):
        return LoginResponse(
            access_token=f"demo-{user.role.value}-{user.id}",
            user=_to_user_read(user),
        )

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password",
    )


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    register_in: RegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> RegisterResponse:
    existing_user = await get_user_by_email(db, register_in.email)
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account already exists for this email.",
        )

    try:
        user = await create_user(
            db=db,
            register_in=register_in,
            hashed_password=get_password_hash(register_in.password),
        )
    except IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account already exists for this email.",
        ) from exc

    return RegisterResponse(user=_to_user_read(user))


async def _read_credentials(request: Request) -> LoginRequest:
    content_type = request.headers.get("content-type", "")
    if content_type.startswith("application/json"):
        return LoginRequest.model_validate(await request.json())

    form = await request.form()
    return LoginRequest(
        email=str(form.get("username") or form.get("email") or ""),
        password=str(form.get("password") or ""),
    )


def _valid_password(hashed_password: str, email: str, password: str) -> bool:
    if hashed_password.startswith("$pbkdf2-sha256$") or hashed_password.startswith("$2"):
        return verify_password(password, hashed_password)
    return _valid_demo_password(email, password)


def _valid_demo_password(email: str, password: str) -> bool:
    demo_passwords = {
        "user123@gmail.com": "12345678",
        "responder123@gmail.com": "12345678",
    }
    return demo_passwords.get(email.lower().strip()) == password


def _to_user_read(user) -> UserRead:
    return UserRead(
        id=str(user.id),
        name=user.full_name,
        email=user.email,
        role=user.role.value,
    )
