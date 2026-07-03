from sqlalchemy import (
    Column,
    Integer,
    Float,
    Date,
    String,
    ForeignKey
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class LoanRepayment(Base):
    __tablename__ = "loan_repayments"

    id = Column(Integer, primary_key=True, index=True)

    loan_id = Column(
        Integer,
        ForeignKey("loans.id")
    )

    installment_number = Column(
        Integer,
        nullable=False
    )

    due_date = Column(
        Date,
        nullable=False
    )

    emi_amount = Column(
        Float,
        nullable=False
    )

    status = Column(
        String(50),
        default="PENDING"
    )

    loan = relationship("Loan")