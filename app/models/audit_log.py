from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

from app.core.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, nullable=True)

    action = Column(String(255), nullable=False)

    ip_address = Column(String(100), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)