from pydantic import BaseModel


class LoanApplicationRequest(BaseModel):
    customer_id: int
    loan_type: str
    loan_amount: float
    interest_rate: float
    tenure_months: int

class LoanDecisionRequest(BaseModel):
    status: str