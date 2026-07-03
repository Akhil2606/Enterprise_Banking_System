from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles
from app.core.dependencies import get_current_user

from app.models.attendance import Attendance
from app.models.user import User

from app.schemas.attendance import (
    AttendanceRequest
)

router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"]
)


@router.post("/")
def mark_attendance(
        attendance_data: AttendanceRequest,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN"
                ]
            )
        )
):

    employee = db.query(User).filter(
        User.id == attendance_data.employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    existing_attendance = db.query(
        Attendance
    ).filter(
        Attendance.employee_id ==
        attendance_data.employee_id,
        Attendance.attendance_date ==
        attendance_data.attendance_date
    ).first()

    if existing_attendance:
        raise HTTPException(
            status_code=400,
            detail="Attendance already marked"
        )

    if attendance_data.status not in [
        "PRESENT",
        "ABSENT"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Status must be PRESENT or ABSENT"
        )

    attendance = Attendance(
        employee_id=attendance_data.employee_id,
        attendance_date=attendance_data.attendance_date,
        status=attendance_data.status
    )

    db.add(attendance)
    db.commit()

    return {
        "message": "Attendance marked successfully"
    }


@router.get("/{employee_id}")
def get_employee_attendance(
        employee_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(Attendance).filter(
        Attendance.employee_id == employee_id
    ).all()