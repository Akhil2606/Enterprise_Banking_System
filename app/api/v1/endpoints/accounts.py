from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles
from app.models.account import Account
from app.core.dependencies import get_current_user
from app.models.joint_account import JointAccount
from app.models.customer import Customer
from datetime import timedelta
from app.models.fixed_deposit import FixedDeposit
from app.models.recurring_deposit import RecurringDeposit

from app.schemas.account import (
    AccountCreate,
    AccountResponse,
    JointAccountCreate,
    FixedDepositCreate,
    RecurringDepositCreate,
    AccountStatementResponse
)

from app.services.account_service import (
    AccountService
)

router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"]
)


@router.post("/")
def create_account(
        account_data: AccountCreate,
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

    account = AccountService.create_account(
        db,
        account_data
    )

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return {
        "message": "Account created successfully",
        "account_number": account.account_number,
        "account_type": account.account_type
    }

@router.get("/")
def get_all_accounts(
        db: Session = Depends(get_db),
        current_user=Depends(require_roles(
            [
                "SUPER_ADMIN",
                "ADMIN",
                "EMPLOYEE"
            ]
        ))
):

    accounts = db.query(Account).all()

    return accounts

@router.post("/joint")
def create_joint_account(
        joint_data: JointAccountCreate,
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

    account = db.query(Account).filter(
        Account.id == joint_data.account_id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    primary_customer = db.query(Customer).filter(
        Customer.id == joint_data.primary_customer_id
    ).first()

    secondary_customer = db.query(Customer).filter(
        Customer.id == joint_data.secondary_customer_id
    ).first()

    if not primary_customer or not secondary_customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    existing = db.query(JointAccount).filter(
        JointAccount.account_id == joint_data.account_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Joint account already exists"
        )

    joint_account = JointAccount(
        account_id=joint_data.account_id,
        primary_customer_id=joint_data.primary_customer_id,
        secondary_customer_id=joint_data.secondary_customer_id
    )

    db.add(joint_account)
    db.commit()

    return {
        "message": "Joint account created successfully"
    }

@router.get("/joint")
def get_joint_accounts(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(JointAccount).all()

@router.post("/fixed-deposit")
def create_fixed_deposit(
        fd_data: FixedDepositCreate,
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

    account = db.query(Account).filter(
        Account.id == fd_data.account_id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    maturity_amount = (
        fd_data.deposit_amount +
        (
            fd_data.deposit_amount *
            fd_data.interest_rate *
            fd_data.tenure_months
        ) / (100 * 12)
    )

    maturity_date = (
        fd_data.start_date +
        timedelta(days=30 * fd_data.tenure_months)
    )

    fd = FixedDeposit(
        account_id=fd_data.account_id,
        deposit_amount=fd_data.deposit_amount,
        interest_rate=fd_data.interest_rate,
        tenure_months=fd_data.tenure_months,
        maturity_amount=round(maturity_amount, 2),
        start_date=fd_data.start_date,
        maturity_date=maturity_date
    )

    db.add(fd)
    db.commit()

    return {
        "message": "Fixed Deposit created successfully",
        "maturity_amount": round(maturity_amount, 2)
    }

@router.get("/fixed-deposit")
def get_fixed_deposits(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(FixedDeposit).all()

@router.post("/recurring-deposit")
def create_recurring_deposit(
        rd_data: RecurringDepositCreate,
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

    account = db.query(Account).filter(
        Account.id == rd_data.account_id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    total_deposit = (
        rd_data.monthly_installment *
        rd_data.tenure_months
    )

    maturity_amount = (
        total_deposit +
        (
            total_deposit *
            rd_data.interest_rate *
            rd_data.tenure_months
        ) / (100 * 12)
    )

    maturity_date = (
        rd_data.start_date +
        timedelta(days=30 * rd_data.tenure_months)
    )

    rd = RecurringDeposit(
        account_id=rd_data.account_id,
        monthly_installment=rd_data.monthly_installment,
        interest_rate=rd_data.interest_rate,
        tenure_months=rd_data.tenure_months,
        maturity_amount=round(maturity_amount, 2),
        start_date=rd_data.start_date,
        maturity_date=maturity_date
    )

    db.add(rd)
    db.commit()

    return {
        "message": "Recurring Deposit created successfully",
        "maturity_amount": round(maturity_amount, 2)
    }

@router.get("/recurring-deposit")
def get_recurring_deposits(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(RecurringDeposit).all()

@router.get(
    "/statement/{account_number}",
    response_model=AccountStatementResponse
)
def get_account_statement(
        account_number: str,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    account = db.query(Account).filter(
        Account.account_number == account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return account

@router.get("/summary/{account_number}")
def get_account_summary(
        account_number: str,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    account = db.query(Account).filter(
        Account.account_number == account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return {
        "account_number": account.account_number,
        "account_type": account.account_type,
        "current_balance": account.balance,
        "account_status": account.status,
        "message": "Account summary generated successfully"
    }

@router.get("/{account_number}")
def get_account_by_number(
        account_number: str,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    account = db.query(Account).filter(
        Account.account_number == account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return account

@router.put("/{account_number}/freeze")
def freeze_account(
        account_number: str,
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

    account = db.query(Account).filter(
        Account.account_number == account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    account.status = "FROZEN"

    db.commit()

    return {
        "message": "Account frozen successfully"
    }

@router.put("/{account_number}/activate")
def activate_account(
        account_number: str,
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

    account = db.query(Account).filter(
        Account.account_number == account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    account.status = "ACTIVE"

    db.commit()

    return {
        "message": "Account activated successfully"
    }

@router.put("/{account_number}/close")
def close_account(
        account_number: str,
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

    account = db.query(Account).filter(
        Account.account_number == account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    account.status = "CLOSED"

    db.commit()

    return {
        "message": "Account closed successfully"
    }

