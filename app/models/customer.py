from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    Boolean,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)

    customer_number = Column(String(50), unique=True, nullable=False)

    first_name = Column(String(100), nullable=False)

    last_name = Column(String(100), nullable=False)

    email = Column(String(100), unique=True, nullable=False)

    phone_number = Column(String(20), unique=True, nullable=False)

    date_of_birth = Column(Date, nullable=False)

    gender = Column(String(20), nullable=False)

    nationality = Column(String(100), nullable=False)

    occupation = Column(String(100), nullable=True)

    annual_income = Column(String(50), nullable=True)

    is_verified = Column(Boolean, default=False)

    created_by = Column(Integer, ForeignKey("users.id"))

    created_at = Column(DateTime, default=datetime.utcnow)

    created_by_user = relationship("User")