from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.shared.model.base import UUIDstampz


class User(Base, UUIDstampz):
    __tablename__ = "users"

    first_name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)

    email: Mapped[str] = mapped_column(
        String(120), nullable=False, index=True, unique=True
    )

    hashed_password: Mapped[str] = mapped_column(
        String(2047),
        nullable=False,
    )

    verification_code: Mapped[str | None] = mapped_column(
        String(20), nullable=True, unique=True, index=True
    )
