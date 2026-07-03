from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles
from app.core.security import hash_password
from app.core.dependencies import get_current_user

from app.models.user import User
from app.models.role import Role

from app.schemas.employee import (
    EmployeeCreateRequest,
    EmployeeUpdateRequest
)

router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)


@router.post("/")
def create_employee(
        employee_data: EmployeeCreateRequest,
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

    existing_user = db.query(User).filter(
        User.email == employee_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Employee already exists"
        )

    employee_role = db.query(Role).filter(
        Role.name == "EMPLOYEE"
    ).first()

    if not employee_role:
        raise HTTPException(
            status_code=404,
            detail="EMPLOYEE role not found"
        )

    employee = User(
        full_name=employee_data.full_name,
        email=employee_data.email,
        phone_number=employee_data.phone_number,
        hashed_password=hash_password(
            employee_data.password
        ),
        role_id=employee_role.id,
        is_verified=True,
        is_active=True
    )

    db.add(employee)
    db.commit()

    return {
        "message": "Employee created successfully"
    }


@router.get("/")
def get_all_employees(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    employee_role = db.query(Role).filter(
        Role.name == "EMPLOYEE"
    ).first()

    return db.query(User).filter(
        User.role_id == employee_role.id
    ).all()


@router.put("/{employee_id}")
def update_employee(
        employee_id: int,
        employee_data: EmployeeUpdateRequest,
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
        User.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    employee.full_name = employee_data.full_name
    employee.email = employee_data.email
    employee.phone_number = employee_data.phone_number

    db.commit()

    return {
        "message": "Employee updated successfully"
    }


@router.delete("/{employee_id}")
def delete_employee(
        employee_id: int,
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
        User.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    db.delete(employee)
    db.commit()

    return {
        "message": "Employee deleted successfully"
    }