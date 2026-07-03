from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles
from app.core.dependencies import get_current_user

from app.models.loan import Loan
from app.models.customer import Customer

from app.schemas.loan import (
    LoanApplicationRequest,
    LoanDecisionRequest
)

from datetime import date, timedelta

from app.models.loan_repayment import LoanRepayment

router = APIRouter(
    prefix="/loans",
    tags=["Loans"]
)


@router.post("/apply")
def apply_loan(
        loan_data: LoanApplicationRequest,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    customer = db.query(Customer).filter(
        Customer.id == loan_data.customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    loan = Loan(
        customer_id=loan_data.customer_id,
        loan_type=loan_data.loan_type,
        loan_amount=loan_data.loan_amount,
        interest_rate=loan_data.interest_rate,
        tenure_months=loan_data.tenure_months
    )

    db.add(loan)
    db.commit()

    return {
        "message": "Loan application submitted successfully"
    }


@router.get("/")
def get_all_loans(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(Loan).all()

@router.put("/{loan_id}/decision")
def loan_decision(
        loan_id: int,
        decision_data: LoanDecisionRequest,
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

    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if not loan:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    if decision_data.status not in [
        "APPROVED",
        "REJECTED"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Status must be APPROVED or REJECTED"
        )

    loan.status = decision_data.status

    db.commit()

    return {
        "message": f"Loan {decision_data.status.lower()} successfully"
    }

@router.get("/{loan_id}/emi")
def calculate_emi(
        loan_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if not loan:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    principal = loan.loan_amount
    annual_rate = loan.interest_rate
    months = loan.tenure_months

    monthly_rate = annual_rate / (12 * 100)

    emi = (
        principal *
        monthly_rate *
        ((1 + monthly_rate) ** months)
    ) / (
        ((1 + monthly_rate) ** months) - 1
    )

    total_payment = emi * months
    total_interest = total_payment - principal

    return {
        "loan_id": loan.id,
        "loan_type": loan.loan_type,
        "loan_amount": principal,
        "interest_rate": annual_rate,
        "tenure_months": months,
        "monthly_emi": round(emi, 2),
        "total_payment": round(total_payment, 2),
        "total_interest": round(total_interest, 2)
    }

@router.post("/{loan_id}/repayment-schedule")
def generate_repayment_schedule(
        loan_id: int,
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

    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if not loan:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    existing_schedule = db.query(
        LoanRepayment
    ).filter(
        LoanRepayment.loan_id == loan_id
    ).first()

    if existing_schedule:
        raise HTTPException(
            status_code=400,
            detail="Repayment schedule already generated"
        )

    principal = loan.loan_amount
    annual_rate = loan.interest_rate
    months = loan.tenure_months

    monthly_rate = annual_rate / (12 * 100)

    emi = (
        principal *
        monthly_rate *
        ((1 + monthly_rate) ** months)
    ) / (
        ((1 + monthly_rate) ** months) - 1
    )

    for month in range(1, months + 1):

        repayment = LoanRepayment(
            loan_id=loan.id,
            installment_number=month,
            due_date=date.today() + timedelta(days=30 * month),
            emi_amount=round(emi, 2)
        )

        db.add(repayment)

    db.commit()

    return {
        "message": "Repayment schedule generated successfully"
    }

@router.get("/{loan_id}/repayment-schedule")
def get_repayment_schedule(
        loan_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    repayments = db.query(
        LoanRepayment
    ).filter(
        LoanRepayment.loan_id == loan_id
    ).all()

    return repayments

@router.put("/{loan_id}/close")
def close_loan(
        loan_id: int,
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

    loan = db.query(Loan).filter(
        Loan.id == loan_id
    ).first()

    if not loan:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    loan.status = "CLOSED"

    db.commit()

    return {
        "message": "Loan closed successfully"
    }