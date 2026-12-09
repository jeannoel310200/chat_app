from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str = Field(min_length=6, max_length=20)


class RegisterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    register_first_name: str
    register_last_name: str
    register_email: str
    created_at: datetime
    updated_at: datetime
    register_sent_code_email: bool
    is_verified_after_register: bool


class CodeVerification(BaseModel):
    code: str
