from pydantic import BaseModel
from datetime import date



class AccountCreate(BaseModel):
    customer_id: int
    account_type: str
    initial_deposit: float


class AccountResponse(BaseModel):
    account_number: str
    account_type: str
    balance: float
    status: str

    class Config:
        from_attributes = True

class JointAccountCreate(BaseModel):
    account_id: int
    primary_customer_id: int
    secondary_customer_id: int

from datetime import date


class FixedDepositCreate(BaseModel):
    account_id: int
    deposit_amount: float
    interest_rate: float
    tenure_months: int
    start_date: date


class RecurringDepositCreate(BaseModel):
    account_id: int
    monthly_installment: float
    interest_rate: float
    tenure_months: int
    start_date: date

class AccountStatementResponse(BaseModel):
    account_number: str
    account_type: str
    customer_id: int
    balance: float
    status: str

    class Config:
        from_attributes = True