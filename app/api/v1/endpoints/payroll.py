from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles
from app.core.dependencies import get_current_user

from app.models.payroll import Payroll
from app.models.user import User

from app.schemas.payroll import PayrollRequest

router = APIRouter(
    prefix="/payroll",
    tags=["Payroll"]
)


@router.post("/")
def generate_payroll(
        payroll_data: PayrollRequest,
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
        User.id == payroll_data.employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    net_salary = (
        payroll_data.basic_salary +
        payroll_data.allowances -
        payroll_data.deductions
    )

    payroll = Payroll(
        employee_id=payroll_data.employee_id,
        basic_salary=payroll_data.basic_salary,
        allowances=payroll_data.allowances,
        deductions=payroll_data.deductions,
        net_salary=net_salary,
        month=payroll_data.month
    )

    db.add(payroll)
    db.commit()

    return {
        "message": "Payroll generated successfully",
        "net_salary": net_salary
    }


@router.get("/{employee_id}")
def get_payroll_history(
        employee_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(Payroll).filter(
        Payroll.employee_id == employee_id
    ).all()