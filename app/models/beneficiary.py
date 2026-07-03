from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class Beneficiary(Base):
    __tablename__ = "beneficiaries"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id")
    )

    beneficiary_name = Column(
        String(100),
        nullable=False
    )

    beneficiary_account_number = Column(
        String(30),
        nullable=False
    )

    bank_name = Column(
        String(100),
        nullable=False
    )

    ifsc_code = Column(
        String(20),
        nullable=False
    )

    customer = relationship("Customer")