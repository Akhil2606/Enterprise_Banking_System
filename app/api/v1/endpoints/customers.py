from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.permissions import require_roles
from sqlalchemy import or_

from app.schemas.customer import (
    CustomerCreate,
    CustomerResponse,
    CustomerKYCRequest,
    AddressRequest,
    NomineeRequest
)

from app.services.customer_service import CustomerService
from app.models.customer import Customer
from app.models.customer_kyc import CustomerKYC
from app.models.address import Address
from app.models.nominee import Nominee

from fastapi import UploadFile, File
import shutil
import os

from app.models.customer_document import CustomerDocument


router = APIRouter(
    prefix="/customers",
    tags=["Customers"]
)


@router.post("/")
def create_customer(
        customer_data: CustomerCreate,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    customer = CustomerService.create_customer(
        db,
        customer_data,
        current_user.id
    )

    return {
        "message": "Customer added successfully",
        "customer_id": customer.id,
        "customer_number": customer.customer_number
    }


@router.get(
    "/",
    response_model=list[CustomerResponse]
)
def get_customers(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(Customer).all()

@router.get(
    "/{customer_id}",
    response_model=CustomerResponse
)
def get_customer_by_id(
        customer_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer

@router.put("/{customer_id}")
def update_customer(
        customer_id: int,
        customer_data: CustomerCreate,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    customer.first_name = customer_data.first_name
    customer.last_name = customer_data.last_name
    customer.email = customer_data.email
    customer.phone_number = customer_data.phone_number
    customer.date_of_birth = customer_data.date_of_birth
    customer.gender = customer_data.gender
    customer.nationality = customer_data.nationality
    customer.occupation = customer_data.occupation
    customer.annual_income = customer_data.annual_income

    db.commit()
    db.refresh(customer)

    return {
        "message": "Customer updated successfully"
    }

@router.delete("/{customer_id}")
def delete_customer(
        customer_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN"
                ]
            )
        )
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    db.delete(customer)
    db.commit()

    return {
        "message": "Customer deleted successfully"
    }

@router.post("/{customer_id}/kyc")
def add_customer_kyc(
        customer_id: int,
        kyc_data: CustomerKYCRequest,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    existing_kyc = db.query(CustomerKYC).filter(
        CustomerKYC.customer_id == customer_id
    ).first()

    if existing_kyc:
        raise HTTPException(
            status_code=400,
            detail="KYC already exists"
        )

    kyc = CustomerKYC(
        customer_id=customer_id,
        aadhaar_number=kyc_data.aadhaar_number,
        pan_number=kyc_data.pan_number
    )

    db.add(kyc)
    db.commit()

    return {
        "message": "Customer KYC added successfully"
    }

@router.put("/{customer_id}/verify")
def verify_customer(
        customer_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN"
                ]
            )
        )
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    kyc = db.query(CustomerKYC).filter(
        CustomerKYC.customer_id == customer_id
    ).first()

    if not kyc:
        raise HTTPException(
            status_code=400,
            detail="KYC not found"
        )

    customer.is_verified = True
    kyc.kyc_status = True

    db.commit()

    return {
        "message": "Customer verified successfully"
    }

@router.post("/{customer_id}/address")
def add_address(
        customer_id: int,
        address_data: AddressRequest,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    existing_address = db.query(Address).filter(
        Address.customer_id == customer_id
    ).first()

    if existing_address:
        raise HTTPException(
            status_code=400,
            detail="Address already exists"
        )

    address = Address(
        customer_id=customer_id,
        address_line_1=address_data.address_line_1,
        address_line_2=address_data.address_line_2,
        city=address_data.city,
        state=address_data.state,
        country=address_data.country,
        postal_code=address_data.postal_code
    )

    db.add(address)
    db.commit()

    return {
        "message": "Customer address added successfully"
    }

@router.get("/{customer_id}/address")
def get_address(
        customer_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    address = db.query(Address).filter(
        Address.customer_id == customer_id
    ).first()

    if not address:
        raise HTTPException(
            status_code=404,
            detail="Address not found"
        )

    return address

@router.put("/{customer_id}/address")
def update_address(
        customer_id: int,
        address_data: AddressRequest,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    address = db.query(Address).filter(
        Address.customer_id == customer_id
    ).first()

    if not address:
        raise HTTPException(
            status_code=404,
            detail="Address not found"
        )

    address.address_line_1 = address_data.address_line_1
    address.address_line_2 = address_data.address_line_2
    address.city = address_data.city
    address.state = address_data.state
    address.country = address_data.country
    address.postal_code = address_data.postal_code

    db.commit()

    return {
        "message": "Customer address updated successfully"
    }

@router.post("/{customer_id}/nominee")
def add_nominee(
        customer_id: int,
        nominee_data: NomineeRequest,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    existing_nominee = db.query(Nominee).filter(
        Nominee.customer_id == customer_id
    ).first()

    if existing_nominee:
        raise HTTPException(
            status_code=400,
            detail="Nominee already exists"
        )

    nominee = Nominee(
        customer_id=customer_id,
        full_name=nominee_data.full_name,
        relationship_with_customer=nominee_data.relationship_with_customer,
        phone_number=nominee_data.phone_number,
        address=nominee_data.address
    )

    db.add(nominee)
    db.commit()

    return {
        "message": "Nominee added successfully"
    }

@router.get("/{customer_id}/nominee")
def get_nominee(
        customer_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    nominee = db.query(Nominee).filter(
        Nominee.customer_id == customer_id
    ).first()

    if not nominee:
        raise HTTPException(
            status_code=404,
            detail="Nominee not found"
        )

    return nominee

@router.put("/{customer_id}/nominee")
def update_nominee(
        customer_id: int,
        nominee_data: NomineeRequest,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    nominee = db.query(Nominee).filter(
        Nominee.customer_id == customer_id
    ).first()

    if not nominee:
        raise HTTPException(
            status_code=404,
            detail="Nominee not found"
        )

    nominee.full_name = nominee_data.full_name
    nominee.relationship_with_customer = nominee_data.relationship_with_customer
    nominee.phone_number = nominee_data.phone_number
    nominee.address = nominee_data.address

    db.commit()

    return {
        "message": "Nominee updated successfully"
    }

@router.delete("/{customer_id}/nominee")
def delete_nominee(
        customer_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN"
                ]
            )
        )
):

    nominee = db.query(Nominee).filter(
        Nominee.customer_id == customer_id
    ).first()

    if not nominee:
        raise HTTPException(
            status_code=404,
            detail="Nominee not found"
        )

    db.delete(nominee)
    db.commit()

    return {
        "message": "Nominee deleted successfully"
    }

@router.get("/search/customer-number/{customer_number}")
def search_customer_by_number(
        customer_number: str,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    customer = db.query(Customer).filter(
        Customer.customer_number == customer_number
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer

@router.get("/search/email")
def search_customer_by_email(
        email: str = Query(...),
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    customer = db.query(Customer).filter(
        Customer.email == email
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer

@router.get("/search/name")
def search_customer_by_name(
        name: str = Query(...),
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    customers = db.query(Customer).filter(
        or_(
            Customer.first_name.ilike(f"%{name}%"),
            Customer.last_name.ilike(f"%{name}%")
        )
    ).all()

    if not customers:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customers

@router.post("/{customer_id}/documents")
def upload_customer_document(
        customer_id: int,
        document_type: str,
        file: UploadFile = File(...),
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    upload_dir = "uploads/customer_documents"

    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(
        upload_dir,
        f"{customer_id}_{file.filename}"
    )

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    document = CustomerDocument(
        customer_id=customer_id,
        document_type=document_type,
        file_path=file_path
    )

    db.add(document)
    db.commit()

    return {
        "message": "Document uploaded successfully",
        "document_path": file_path
    }

@router.get("/{customer_id}/documents")
def get_customer_documents(
        customer_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    documents = db.query(CustomerDocument).filter(
        CustomerDocument.customer_id == customer_id
    ).all()

    return documents