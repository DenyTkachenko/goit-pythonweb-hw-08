from datetime import date, datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict

# Базова схема (спільні поля)
class ContactBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str  = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: str = Field(..., min_length=3, max_length=50)
    birthday: date
    extra: str | None = None

# Створення
class ContactCreate(ContactBase):
    pass

# Повне оновлення (PUT)
class ContactUpdatePut(ContactBase):
    pass

# Часткове оновлення (PATCH)
class ContactUpdatePatch(BaseModel):
    first_name: str | None = Field(None, min_length=1, max_length=100)
    last_name: str | None = Field(None, min_length=1, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(None, min_length=3, max_length=50)
    birthday: date | None = None
    extra: str | None = None

# Вивід
class ContactOut(ContactBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
