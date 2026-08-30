from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr


class CustomerCreate(BaseModel):
    customer_code: str
    first_name: str
    last_name: str | None = None
    phone: str
    email: EmailStr | None = None
    date_of_birth: date | None = None


class CustomerUpdate(BaseModel):
    customer_code: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    date_of_birth: date | None = None


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_code: str
    first_name: str
    last_name: str | None
    phone: str
    email: str | None
    date_of_birth: date | None
    manager_id: int