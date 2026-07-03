from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class JointAccount(Base):
    __tablename__ = "joint_accounts"

    id = Column(Integer, primary_key=True, index=True)

    account_id = Column(
        Integer,
        ForeignKey("accounts.id")
    )

    primary_customer_id = Column(
        Integer,
        ForeignKey("customers.id")
    )

    secondary_customer_id = Column(
        Integer,
        ForeignKey("customers.id")
    )

    account = relationship("Account")