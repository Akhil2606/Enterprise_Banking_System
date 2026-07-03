from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey
)
from datetime import datetime

from app.core.database import Base


class LoginHistory(Base):
    __tablename__ = "login_history"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    ip_address = Column(
        String(100)
    )

    status = Column(
        String(50)
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )