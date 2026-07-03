from pydantic import BaseModel
from datetime import date


class LeaveRequest(BaseModel):
    employee_id: int
    leave_type: str
    start_date: date
    end_date: date
    reason: str


class LeaveDecisionRequest(BaseModel):
    status: str