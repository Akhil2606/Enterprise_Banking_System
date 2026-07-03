from pydantic import BaseModel, EmailStr


class EmployeeCreateRequest(BaseModel):
    full_name: str
    email: EmailStr
    phone_number: str
    password: str


class EmployeeUpdateRequest(BaseModel):
    full_name: str
    email: EmailStr
    phone_number: str