import random

from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.customer import Customer
from app.schemas.account import AccountCreate


class AccountService:

    @staticmethod
    def create_account(
            db: Session,
            account_data: AccountCreate
    ):

        customer = db.query(Customer).filter(
            Customer.id == account_data.customer_id
        ).first()

        if not customer:
            return None

        account_number = str(
            random.randint(
                100000000000,
                999999999999
            )
        )

        account = Account(
            account_number=account_number,
            customer_id=account_data.customer_id,
            account_type=account_data.account_type,
            balance=account_data.initial_deposit
        )

        db.add(account)
        db.commit()
        db.refresh(account)

        return account