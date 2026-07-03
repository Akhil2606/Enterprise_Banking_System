from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime
)
from datetime import datetime

from app.core.database import Base


class Branch(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, index=True)

    branch_name = Column(
        String(100),
        nullable=False
    )

    branch_code = Column(
        String(20),
        unique=True,
        nullable=False
    )

    address = Column(
        String(255),
        nullable=False
    )

    city = Column(
        String(100),
        nullable=False
    )

    state = Column(
        String(100),
        nullable=False
    )

    ifsc_code = Column(
        String(20),
        unique=True,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )