from pydantic import BaseModel
from datetime import date


class AttendanceRequest(BaseModel):
    employee_id: int
    attendance_date: date
    status: str