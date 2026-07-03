from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Date,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class ScheduledTransfer(Base):
    __tablename__ = "scheduled_transfers"

    id = Column(Integer, primary_key=True, index=True)

    account_id = Column(
        Integer,
        ForeignKey("accounts.id")
    )

    beneficiary_account_number = Column(
        String(30),
        nullable=False
    )

    amount = Column(
        Float,
        nullable=False
    )

    transfer_date = Column(
        Date,
        nullable=False
    )

    status = Column(
        String(50),
        default="SCHEDULED"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    account = relationship("Account")