from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles
from app.core.dependencies import get_current_user

from app.models.leave import Leave
from app.models.user import User

from app.schemas.leave import (
    LeaveRequest,
    LeaveDecisionRequest
)

router = APIRouter(
    prefix="/leaves",
    tags=["Leaves"]
)


@router.post("/")
def apply_leave(
        leave_data: LeaveRequest,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    employee = db.query(User).filter(
        User.id == leave_data.employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    leave = Leave(
        employee_id=leave_data.employee_id,
        leave_type=leave_data.leave_type,
        start_date=leave_data.start_date,
        end_date=leave_data.end_date,
        reason=leave_data.reason
    )

    db.add(leave)
    db.commit()

    return {
        "message": "Leave applied successfully"
    }


@router.put("/{leave_id}/decision")
def leave_decision(
        leave_id: int,
        decision_data: LeaveDecisionRequest,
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

    leave = db.query(Leave).filter(
        Leave.id == leave_id
    ).first()

    if not leave:
        raise HTTPException(
            status_code=404,
            detail="Leave request not found"
        )

    if decision_data.status not in [
        "APPROVED",
        "REJECTED"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Status must be APPROVED or REJECTED"
        )

    leave.status = decision_data.status

    db.commit()

    return {
        "message": f"Leave {decision_data.status.lower()} successfully"
    }


@router.get("/{employee_id}")
def get_leave_history(
        employee_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(Leave).filter(
        Leave.employee_id == employee_id
    ).all()