from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    first_name: str
    last_name: str
    email: str
    gender: str
    role: str
    country: str
    city: str
    created_at: datetime
    updated_at: datetime
