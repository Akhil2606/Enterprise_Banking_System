from pydantic import BaseModel, EmailStr
from datetime import date


class CustomerCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone_number: str
    date_of_birth: date
    gender: str
    nationality: str
    occupation: str
    annual_income: str


class CustomerResponse(BaseModel):
    id: int
    customer_number: str
    first_name: str
    last_name: str
    email: str
    phone_number: str
    is_verified: bool

    class Config:
        from_attributes = True

class CustomerKYCRequest(BaseModel):
    aadhaar_number: str
    pan_number: str


class CustomerVerificationResponse(BaseModel):
    message: str

class AddressRequest(BaseModel):
    address_line_1: str
    address_line_2: str | None = None
    city: str
    state: str
    country: str
    postal_code: str

class NomineeRequest(BaseModel):
    full_name: str
    relationship_with_customer: str
    phone_number: str
    address: str