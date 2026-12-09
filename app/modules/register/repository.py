from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.register.model import Register


class RegisterRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_email(self, email: str) -> Register:
        result = await self.db.execute(
            select(Register).where(Register.register_email == email)
        )
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Register:
        result = await self.db.execute(
            select(Register).where(Register.register_code == code)
        )
        return result.scalar_one_or_none()

    async def create(self, payload: dict) -> Register:
        register = Register(**payload)
        self.db.add(register)
        await self.db.commit()
        await self.db.refresh(register)
        return register

    async def update(self, register: Register, data: dict):
        for keys, values in data.items():
            setattr(register, keys, values)
        await self.db.commit()
        await self.db.refresh(register)
        return register

    async def delete(self, register: Register) -> None:
        await self.db.delete(register)
        await self.db.commit()
