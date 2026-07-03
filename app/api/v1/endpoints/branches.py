from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session
from app.models.user import User
from app.core.database import get_db
from app.core.permissions import require_roles
from app.core.dependencies import get_current_user
from app.models.customer import Customer
from sqlalchemy import func

from app.models.branch import Branch

from app.schemas.branch import (
    BranchCreateRequest
)

router = APIRouter(
    prefix="/branches",
    tags=["Branches"]
)


@router.post("/")
def create_branch(
        branch_data: BranchCreateRequest,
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

    existing_branch = db.query(Branch).filter(
        Branch.branch_code ==
        branch_data.branch_code
    ).first()

    if existing_branch:
        raise HTTPException(
            status_code=400,
            detail="Branch code already exists"
        )

    branch = Branch(
        branch_name=branch_data.branch_name,
        branch_code=branch_data.branch_code,
        address=branch_data.address,
        city=branch_data.city,
        state=branch_data.state,
        ifsc_code=branch_data.ifsc_code
    )

    db.add(branch)
    db.commit()

    return {
        "message": "Branch created successfully"
    }


@router.get("/")
def get_all_branches(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(Branch).all()


@router.put("/{branch_id}")
def update_branch(
        branch_id: int,
        branch_data: BranchCreateRequest,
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

    branch = db.query(Branch).filter(
        Branch.id == branch_id
    ).first()

    if not branch:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    branch.branch_name = branch_data.branch_name
    branch.branch_code = branch_data.branch_code
    branch.address = branch_data.address
    branch.city = branch_data.city
    branch.state = branch_data.state
    branch.ifsc_code = branch_data.ifsc_code

    db.commit()

    return {
        "message": "Branch updated successfully"
    }


@router.delete("/{branch_id}")
def delete_branch(
        branch_id: int,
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

    branch = db.query(Branch).filter(
        Branch.id == branch_id
    ).first()

    if not branch:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    db.delete(branch)
    db.commit()

    return {
        "message": "Branch deleted successfully"
    }

@router.put("/{branch_id}/assign-employee/{employee_id}")
def assign_employee_to_branch(
        branch_id: int,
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

    branch = db.query(Branch).filter(
        Branch.id == branch_id
    ).first()

    if not branch:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    employee = db.query(User).filter(
        User.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    employee.branch_id = branch_id

    db.commit()

    return {
        "message": "Employee assigned to branch successfully"
    }

@router.get("/{branch_id}/employees")
def get_branch_employees(
        branch_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    branch = db.query(Branch).filter(
        Branch.id == branch_id
    ).first()

    if not branch:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    employees = db.query(User).filter(
        User.branch_id == branch_id
    ).all()

    return employees

@router.put("/reassign/{employee_id}/{new_branch_id}")
def reassign_employee(
        employee_id: int,
        new_branch_id: int,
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

    branch = db.query(Branch).filter(
        Branch.id == new_branch_id
    ).first()

    if not branch:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    employee.branch_id = new_branch_id

    db.commit()

    return {
        "message": "Employee reassigned successfully"
    }

@router.get("/{branch_id}/employee-report")
def branch_employee_report(
        branch_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    branch = db.query(Branch).filter(
        Branch.id == branch_id
    ).first()

    if not branch:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    employee_count = db.query(User).filter(
        User.branch_id == branch_id
    ).count()

    return {
        "branch_name": branch.branch_name,
        "branch_code": branch.branch_code,
        "total_employees": employee_count
    }

@router.get("/customer-report")
def customer_report(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    total_customers = db.query(Customer).count()

    return {
        "total_customers": total_customers
    }

@router.get("/{branch_id}/summary")
def branch_summary_report(
        branch_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    branch = db.query(Branch).filter(
        Branch.id == branch_id
    ).first()

    if not branch:
        raise HTTPException(
            status_code=404,
            detail="Branch not found"
        )

    employee_count = db.query(User).filter(
        User.branch_id == branch_id
    ).count()

    total_branches = db.query(Branch).count()

    return {
        "branch_id": branch.id,
        "branch_name": branch.branch_name,
        "branch_code": branch.branch_code,
        "city": branch.city,
        "state": branch.state,
        "employees_assigned": employee_count,
        "total_bank_branches": total_branches
    }