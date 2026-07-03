from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class Nominee(Base):
    __tablename__ = "nominees"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        unique=True
    )

    full_name = Column(String(100), nullable=False)

    relationship_with_customer = Column(
        String(100),
        nullable=False
    )

    phone_number = Column(String(20), nullable=False)

    address = Column(String(255), nullable=False)

    customer = relationship("Customer")