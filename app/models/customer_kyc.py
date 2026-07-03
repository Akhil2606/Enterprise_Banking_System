from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class CustomerKYC(Base):
    __tablename__ = "customer_kyc"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        unique=True
    )

    aadhaar_number = Column(String(20), unique=True)

    pan_number = Column(String(20), unique=True)

    kyc_status = Column(Boolean, default=False)

    customer = relationship("Customer")