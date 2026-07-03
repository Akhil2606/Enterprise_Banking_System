from pydantic import BaseModel
from datetime import date



class DepositRequest(BaseModel):
    account_number: str
    amount: float
    description: str | None = None


class WithdrawRequest(BaseModel):
    account_number: str
    amount: float
    description: str | None = None

class FundTransferRequest(BaseModel):
    from_account_number: str
    to_account_number: str
    amount: float
    description: str | None = None

class UPITransferRequest(BaseModel):
    from_account_number: str
    upi_id: str
    amount: float
    description: str | None = None


class NEFTRTGSRequest(BaseModel):
    from_account_number: str
    beneficiary_account_number: str
    transfer_type: str
    amount: float
    description: str | None = None

class BeneficiaryRequest(BaseModel):
    customer_id: int
    beneficiary_name: str
    beneficiary_account_number: str
    bank_name: str
    ifsc_code: str


class ScheduledTransferRequest(BaseModel):
    account_number: str
    beneficiary_account_number: str
    amount: float
    transfer_date: date