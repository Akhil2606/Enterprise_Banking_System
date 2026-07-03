from sqlalchemy import (
    Column,
    Integer,
    Float,
    Date,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class RecurringDeposit(Base):
    __tablename__ = "recurring_deposits"

    id = Column(Integer, primary_key=True, index=True)

    account_id = Column(
        Integer,
        ForeignKey("accounts.id")
    )

    monthly_installment = Column(
        Float,
        nullable=False
    )

    interest_rate = Column(
        Float,
        nullable=False
    )

    tenure_months = Column(
        Integer,
        nullable=False
    )

    maturity_amount = Column(
        Float,
        nullable=False
    )

    start_date = Column(
        Date,
        nullable=False
    )

    maturity_date = Column(
        Date,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    account = relationship("Account")