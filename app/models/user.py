from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime
from sqlalchemy import ForeignKey
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(100), nullable=False)

    email = Column(String(100), unique=True, nullable=False)

    phone_number = Column(String(20), unique=True, nullable=False)

    hashed_password = Column(String(255), nullable=False)

    is_active = Column(Boolean, default=True)

    branch_id = Column(
    Integer,
    ForeignKey("branches.id"),
    nullable=True
)

    is_verified = Column(Boolean, default=False)

    mfa_enabled = Column(Boolean, default=False)

    otp = Column(String(10), nullable=True)

    otp_expiry = Column(DateTime, nullable=True)

    reset_token = Column(String(255), nullable=True)

    failed_login_attempts = Column(Integer, default=0)

    account_locked = Column(Boolean, default=False)

    role_id = Column(Integer, ForeignKey("roles.id"))

    created_at = Column(DateTime, default=datetime.utcnow)

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    role = relationship("Role", back_populates="users")