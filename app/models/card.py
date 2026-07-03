from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class Card(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True, index=True)

    account_id = Column(
        Integer,
        ForeignKey("accounts.id")
    )

    card_number = Column(
        String(20),
        unique=True,
        nullable=False
    )

    card_type = Column(
        String(50),
        nullable=False
    )

    card_limit = Column(
        Float,
        default=0
    )

    status = Column(
        String(50),
        default="ACTIVE"
    )

    pin = Column(
        String(10),
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    account = relationship("Account")