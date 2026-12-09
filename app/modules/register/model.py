from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.shared.model.base import UUIDstampz


class Register(Base, UUIDstampz):
    __tablename__ = "register"

    register_first_name: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )
    register_last_name: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )

    register_email: Mapped[str] = mapped_column(
        String(120), nullable=False, index=True, unique=True
    )

    register_password: Mapped[str] = mapped_column(
        String(2047),
        nullable=False,
    )

    register_code: Mapped[str | None] = mapped_column(
        String(20), nullable=True, unique=True, index=True
    )

    register_token: Mapped[str | None] = mapped_column(
        String(1024),
        nullable=True,
        unique=True,
    )

    register_sent_code_email: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    is_verified_after_register: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
