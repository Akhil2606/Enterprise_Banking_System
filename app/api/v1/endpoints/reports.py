import os
import pandas as pd

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.responses import FileResponse

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.account import Account
from app.models.transaction import Transaction

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)

PDF_DIR = "exports/pdf"
CSV_DIR = "exports/csv"


@router.get("/statement/pdf/{account_id}")
def generate_pdf_statement(
        account_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    account = db.query(Account).filter(
        Account.id == account_id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    transactions = db.query(Transaction).filter(
        Transaction.account_id == account_id
    ).all()

    os.makedirs(PDF_DIR, exist_ok=True)

    file_path = os.path.join(
        PDF_DIR,
        f"statement_{account_id}.pdf"
    )

    doc = SimpleDocTemplate(file_path)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            f"Account Statement - {account.account_number}",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 20))

    for txn in transactions:

        text = (
            f"Transaction ID: {txn.id}"
            f"<br/>Type: {txn.transaction_type}"
            f"<br/>Amount: {txn.amount}"
            "<br/><br/>"
        )

        elements.append(
            Paragraph(
                text,
                styles["BodyText"]
            )
        )

    doc.build(elements)

    return FileResponse(
        file_path,
        media_type="application/pdf",
        filename=f"statement_{account_id}.pdf"
    )


@router.get("/transactions/csv")
def export_transactions_csv(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    transactions = db.query(
        Transaction
    ).all()

    os.makedirs(CSV_DIR, exist_ok=True)

    file_path = os.path.join(
        CSV_DIR,
        "transactions.csv"
    )

    data = []

    for txn in transactions:

        data.append(
            {
                "Transaction ID": txn.id,
                "Account ID": txn.account_id,
                "Type": txn.transaction_type,
                "Amount": txn.amount
            }
        )

    df = pd.DataFrame(data)

    df.to_csv(
        file_path,
        index=False
    )

    return FileResponse(
        file_path,
        media_type="text/csv",
        filename="transactions.csv"
    )