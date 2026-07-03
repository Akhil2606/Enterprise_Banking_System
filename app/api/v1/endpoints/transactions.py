from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles
from app.core.dependencies import get_current_user

from app.models.account import Account
from app.models.transaction import Transaction
from app.models.beneficiary import Beneficiary
from app.models.customer import Customer
from app.models.scheduled_transfer import ScheduledTransfer

from app.schemas.transaction import (
    DepositRequest,
    WithdrawRequest,
    FundTransferRequest,
    UPITransferRequest,
    NEFTRTGSRequest,
    BeneficiaryRequest,
    ScheduledTransferRequest
)

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


@router.post("/deposit")
def deposit_money(
        deposit_data: DepositRequest,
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
        Account.account_number ==
        deposit_data.account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if account.status != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Account is not active"
        )

    account.balance += deposit_data.amount

    transaction = Transaction(
        account_id=account.id,
        transaction_type="DEPOSIT",
        amount=deposit_data.amount,
        description=deposit_data.description
    )

    db.add(transaction)
    db.commit()

    return {
        "message": "Amount deposited successfully",
        "updated_balance": account.balance
    }


@router.post("/withdraw")
def withdraw_money(
        withdraw_data: WithdrawRequest,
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
        Account.account_number ==
        withdraw_data.account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if account.status != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Account is not active"
        )

    if account.balance < withdraw_data.amount:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    account.balance -= withdraw_data.amount

    transaction = Transaction(
        account_id=account.id,
        transaction_type="WITHDRAWAL",
        amount=withdraw_data.amount,
        description=withdraw_data.description
    )

    db.add(transaction)
    db.commit()

    return {
        "message": "Amount withdrawn successfully",
        "updated_balance": account.balance
    }

@router.post("/transfer")
def transfer_funds(
        transfer_data: FundTransferRequest,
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

    sender_account = db.query(Account).filter(
        Account.account_number ==
        transfer_data.from_account_number
    ).first()

    if not sender_account:
        raise HTTPException(
            status_code=404,
            detail="Sender account not found"
        )

    receiver_account = db.query(Account).filter(
        Account.account_number ==
        transfer_data.to_account_number
    ).first()

    if not receiver_account:
        raise HTTPException(
            status_code=404,
            detail="Receiver account not found"
        )

    if sender_account.status != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Sender account is not active"
        )

    if receiver_account.status != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Receiver account is not active"
        )

    if sender_account.balance < transfer_data.amount:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    sender_account.balance -= transfer_data.amount
    receiver_account.balance += transfer_data.amount

    debit_transaction = Transaction(
        account_id=sender_account.id,
        transaction_type="TRANSFER_DEBIT",
        amount=transfer_data.amount,
        description=transfer_data.description
    )

    credit_transaction = Transaction(
        account_id=receiver_account.id,
        transaction_type="TRANSFER_CREDIT",
        amount=transfer_data.amount,
        description=transfer_data.description
    )

    db.add(debit_transaction)
    db.add(credit_transaction)

    db.commit()

    return {
        "message": "Fund transfer successful",
        "sender_balance": sender_account.balance,
        "receiver_balance": receiver_account.balance
    }

@router.get("/history/{account_number}")
def get_transaction_history(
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

    transactions = db.query(Transaction).filter(
        Transaction.account_id == account.id
    ).all()

    return transactions

@router.post("/upi-transfer")
def upi_transfer(
        upi_data: UPITransferRequest,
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
        Account.account_number ==
        upi_data.from_account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if account.status != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Account is not active"
        )

    if account.balance < upi_data.amount:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    if "@" not in upi_data.upi_id:
        raise HTTPException(
            status_code=400,
            detail="Invalid UPI ID"
        )

    account.balance -= upi_data.amount

    transaction = Transaction(
        account_id=account.id,
        transaction_type="UPI_TRANSFER",
        amount=upi_data.amount,
        description=(
            f"UPI: {upi_data.upi_id} - "
            f"{upi_data.description}"
        )
    )

    db.add(transaction)
    db.commit()

    return {
        "message": "UPI transfer successful",
        "updated_balance": account.balance
    }

@router.post("/bank-transfer")
def neft_rtgs_transfer(
        transfer_data: NEFTRTGSRequest,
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
        Account.account_number ==
        transfer_data.from_account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if account.status != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Account is not active"
        )

    if account.balance < transfer_data.amount:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance"
        )

    if transfer_data.transfer_type not in [
        "NEFT",
        "RTGS"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Transfer type must be NEFT or RTGS"
        )

    account.balance -= transfer_data.amount

    transaction = Transaction(
        account_id=account.id,
        transaction_type=transfer_data.transfer_type,
        amount=transfer_data.amount,
        description=(
            f"Beneficiary: "
            f"{transfer_data.beneficiary_account_number}"
        )
    )

    db.add(transaction)
    db.commit()

    return {
        "message": (
            f"{transfer_data.transfer_type} "
            f"transfer successful"
        ),
        "updated_balance": account.balance
    }

@router.post("/beneficiary")
def add_beneficiary(
        beneficiary_data: BeneficiaryRequest,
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
        Customer.id == beneficiary_data.customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    beneficiary = Beneficiary(
        customer_id=beneficiary_data.customer_id,
        beneficiary_name=beneficiary_data.beneficiary_name,
        beneficiary_account_number=beneficiary_data.beneficiary_account_number,
        bank_name=beneficiary_data.bank_name,
        ifsc_code=beneficiary_data.ifsc_code
    )

    db.add(beneficiary)
    db.commit()

    return {
        "message": "Beneficiary added successfully"
    }

@router.get("/beneficiary/{customer_id}")
def get_beneficiaries(
        customer_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(Beneficiary).filter(
        Beneficiary.customer_id == customer_id
    ).all()

@router.delete("/beneficiary/{beneficiary_id}")
def delete_beneficiary(
        beneficiary_id: int,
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

    beneficiary = db.query(Beneficiary).filter(
        Beneficiary.id == beneficiary_id
    ).first()

    if not beneficiary:
        raise HTTPException(
            status_code=404,
            detail="Beneficiary not found"
        )

    db.delete(beneficiary)
    db.commit()

    return {
        "message": "Beneficiary deleted successfully"
    }

@router.post("/schedule-transfer")
def schedule_transfer(
        transfer_data: ScheduledTransferRequest,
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
        Account.account_number ==
        transfer_data.account_number
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    scheduled_transfer = ScheduledTransfer(
        account_id=account.id,
        beneficiary_account_number=transfer_data.beneficiary_account_number,
        amount=transfer_data.amount,
        transfer_date=transfer_data.transfer_date
    )

    db.add(scheduled_transfer)
    db.commit()

    return {
        "message": "Transfer scheduled successfully"
    }

@router.get("/scheduled-transfers")
def get_scheduled_transfers(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(
        ScheduledTransfer
    ).all()

@router.delete("/scheduled-transfer/{transfer_id}")
def cancel_scheduled_transfer(
        transfer_id: int,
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

    transfer = db.query(
        ScheduledTransfer
    ).filter(
        ScheduledTransfer.id == transfer_id
    ).first()

    if not transfer:
        raise HTTPException(
            status_code=404,
            detail="Scheduled transfer not found"
        )

    transfer.status = "CANCELLED"

    db.commit()

    return {
        "message": "Scheduled transfer cancelled successfully"
    }