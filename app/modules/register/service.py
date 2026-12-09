from fastapi import HTTPException, status

from app.core.email import EmailService
from app.core.security import (
    _generate_code_verify,
    create_access_token,
    decode_token,
    hash_password,
)
from app.modules.register.model import Register
from app.modules.register.repository import RegisterRepository
from app.modules.register.schema import CodeVerification, RegisterCreate
from app.modules.users.model import User
from app.modules.users.repository import UserRepository

_CODE_ATTEMPTS = 5


class CodeGenerator:
    def __init__(self, register_code: RegisterRepository):
        self.register_code = register_code

    async def generate_code(self):
        code_verification: str | None = None
        for _ in range(_CODE_ATTEMPTS):
            candidate = _generate_code_verify()
            if not await self.register_code.get_by_code(candidate):
                code_verification = candidate
                break

        if code_verification is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Code generation failed",
            )
        return code_verification


class RegisterService:
    def __init__(
        self,
        _code: CodeGenerator,
        email_service: EmailService,
        user_repo: UserRepository,
        register_repo: RegisterRepository,
    ):

        self._code = _code
        self.email_service = email_service
        self.user_repo = user_repo
        self.register_repo = register_repo

    async def register(self, payload: RegisterCreate) -> User | Register:
        check_user_email = await self.user_repo.get_by_email(payload.email)
        if check_user_email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Email already registered"
            )
        check_email_register = await self.register_repo.get_by_email(payload.email)
        if check_email_register:
            await self.register_repo.delete(check_email_register)

        code_verification = await self._code.generate_code()

        create = await self.register_repo.create(
            {
                "register_first_name": payload.first_name,
                "register_last_name": payload.last_name,
                "register_email": payload.email,
                "register_password": hash_password(payload.password),
                "register_gender": payload.gender,
                "register_country": payload.country,
                "register_city": payload.city,
                "register_code": code_verification,
            }
        )

        try:
            send = await self.email_service.send_an_email(
                create.register_email, create.register_code
            )
        except Exception:
            send = False
        if not send:
            user = await self.user_repo.create(
                {
                    "first_name": create.register_first_name,
                    "last_name": create.register_last_name,
                    "email": create.register_email,
                    "hashed_password": create.register_password,
                    "gender": create.register_gender,
                    "country": create.register_country,
                    "city": create.register_city,
                    "role": create.register_role,
                    "gender": create.register_gender,
                }
            )
            await self.register_repo.delete(create)
            return user

        return await self.register_repo.update(
            create,
            {
                "register_token": create_access_token(
                    str(create.id), create.register_email, create.register_role
                ),
                "register_sent_code_email": True,
            },
        )

    async def code_verification_register(
        self, payload: CodeVerification
    ) -> User | None:
        check = await self.register_repo.get_by_code(payload.code)
        print(check)
        if not check or None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid code or not found",
            )
        token = decode_token(check.register_token)
        if not token or None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )
        token_email = token["email"]
        if token_email != check.register_email:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
            )
        user = await self.user_repo.create(
            {
                "first_name": check.register_first_name,
                "last_name": check.register_last_name,
                "email": check.register_email,
                "hashed_password": check.register_password,
                "gender": check.register_gender,
                "country": check.register_country,
                "city": check.register_city,
                "role": check.register_role,
                "gender": check.register_gender,
            }
        )
        await self.register_repo.delete(check)
        return user
