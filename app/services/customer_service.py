import uuid

from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate


class CustomerService:

    @staticmethod
    def create_customer(
            db: Session,
            customer_data: CustomerCreate,
            user_id: int
    ):

        customer = Customer(
            customer_number=str(uuid.uuid4())[:8],
            first_name=customer_data.first_name,
            last_name=customer_data.last_name,
            email=customer_data.email,
            phone_number=customer_data.phone_number,
            date_of_birth=customer_data.date_of_birth,
            gender=customer_data.gender,
            nationality=customer_data.nationality,
            occupation=customer_data.occupation,
            annual_income=customer_data.annual_income,
            created_by=user_id
        )

        db.add(customer)
        db.commit()
        db.refresh(customer)

        return customer