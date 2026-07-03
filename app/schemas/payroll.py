from pydantic import BaseModel


class PayrollRequest(BaseModel):
    employee_id: int
    basic_salary: float
    allowances: float = 0
    deductions: float = 0
    month: str