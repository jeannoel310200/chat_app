from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.email import EmailService
from app.db.session import get_db
from app.modules.register.model import Register
from app.modules.register.repository import RegisterRepository
from app.modules.register.schema import CodeVerification, RegisterCreate, RegisterRead
from app.modules.register.service import CodeGenerator, RegisterService
from app.modules.users.repository import UserRepository
from app.modules.users.schema import UserRead


def get_service(db: AsyncSession = Depends(get_db)) -> RegisterService:
    return RegisterService(
        CodeGenerator(RegisterRepository(db)),
        EmailService,
        UserRepository(db),
        RegisterRepository(db),
    )


router = APIRouter(prefix="/register", tags=["register"])


@router.post(
    "/user_register",
    response_model=RegisterRead | UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="user register",
)
async def register(
    request: Request,
    payload: RegisterCreate,
    service: RegisterService = Depends(get_service),
) -> RegisterRead:

    result = await service.register(payload)
    if isinstance(result, Register):
        return RegisterRead.model_validate(result)
    return UserRead.model_validate(result)


@router.post(
    "/code_register_verification",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
    summary="code verification after register",
)
async def code_verification(
    request: Request,
    payload: CodeVerification,
    service: RegisterService = Depends(get_service),
) -> UserRead:

    result = await service.code_verification_register(payload)
    return UserRead.model_validate(result)
