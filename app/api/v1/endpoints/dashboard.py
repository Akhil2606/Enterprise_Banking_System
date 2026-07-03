from fastapi import (
    APIRouter,
    Depends
)

from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.permissions import require_roles
from app.core.dependencies import get_current_user

from app.models.customer import Customer
from app.models.account import Account
from app.models.transaction import Transaction
from app.models.loan import Loan
from app.models.user import User
from app.models.role import Role

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/admin")
def admin_dashboard(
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

    employee_role = db.query(Role).filter(
        Role.name == "EMPLOYEE"
    ).first()

    employee_count = 0

    if employee_role:
        employee_count = db.query(User).filter(
            User.role_id == employee_role.id
        ).count()

    return {
        "total_customers": db.query(Customer).count(),
        "total_accounts": db.query(Account).count(),
        "total_transactions": db.query(Transaction).count(),
        "total_loans": db.query(Loan).count(),
        "total_employees": employee_count
    }


@router.get("/customer")
def customer_dashboard(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    customer_accounts = db.query(Account).count()

    customer_loans = db.query(Loan).filter(
        Loan.customer_id == current_user.id
    ).count()

    return {
        "customer_id": current_user.id,
        "total_accounts": customer_accounts,
        "total_loans": customer_loans,
        "notifications": "Welcome to Enterprise Banking System"
    }

@router.get("/revenue-report")
def revenue_report(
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

    total_deposits = db.query(
        func.sum(Transaction.amount)
    ).filter(
        Transaction.transaction_type == "DEPOSIT"
    ).scalar() or 0

    total_loan_amount = db.query(
        func.sum(Loan.loan_amount)
    ).filter(
        Loan.status == "APPROVED"
    ).scalar() or 0

    return {
        "total_deposits": total_deposits,
        "approved_loan_amount": total_loan_amount,
        "estimated_revenue": round(
            total_loan_amount * 0.08,
            2
        )
    }

@router.get("/transaction-report")
def transaction_report(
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

    total_transactions = db.query(
        Transaction
    ).count()

    total_deposits = db.query(
        Transaction
    ).filter(
        Transaction.transaction_type == "DEPOSIT"
    ).count()

    total_withdrawals = db.query(
        Transaction
    ).filter(
        Transaction.transaction_type == "WITHDRAWAL"
    ).count()

    total_transfers = db.query(
        Transaction
    ).filter(
        Transaction.transaction_type.in_(
            [
                "TRANSFER",
                "UPI_TRANSFER",
                "NEFT",
                "RTGS"
            ]
        )
    ).count()

    return {
        "total_transactions": total_transactions,
        "total_deposits": total_deposits,
        "total_withdrawals": total_withdrawals,
        "total_transfers": total_transfers
    }

@router.get("/loan-report")
def loan_report(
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

    total_loans = db.query(
        Loan
    ).count()

    approved_loans = db.query(
        Loan
    ).filter(
        Loan.status == "APPROVED"
    ).count()

    pending_loans = db.query(
        Loan
    ).filter(
        Loan.status == "PENDING"
    ).count()

    rejected_loans = db.query(
        Loan
    ).filter(
        Loan.status == "REJECTED"
    ).count()

    total_loan_amount = db.query(
        func.sum(Loan.loan_amount)
    ).scalar() or 0

    return {
        "total_loans": total_loans,
        "approved_loans": approved_loans,
        "pending_loans": pending_loans,
        "rejected_loans": rejected_loans,
        "total_loan_amount": total_loan_amount
    }

@router.get("/fraud-report")
def fraud_report(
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

    suspicious_transactions = db.query(
        Transaction
    ).filter(
        Transaction.amount >= 500000
    ).all()

    return {
        "suspicious_transaction_count":
            len(suspicious_transactions),
        "transactions": suspicious_transactions
    }