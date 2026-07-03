import os
import shutil

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.customer import Customer
from app.models.file_upload import FileUpload

router = APIRouter(
    prefix="/files",
    tags=["Files"]
)

UPLOAD_DIR = "uploads/customer_documents"


@router.post("/upload/{customer_id}")
def upload_customer_document(
        customer_id: int,
        file: UploadFile = File(...),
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

    os.makedirs(
        UPLOAD_DIR,
        exist_ok=True
    )

    file_path = os.path.join(
        UPLOAD_DIR,
        file.filename
    )

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(
            file.file,
            buffer
        )

    upload = FileUpload(
        customer_id=customer_id,
        file_name=file.filename,
        file_path=file_path
    )

    db.add(upload)
    db.commit()

    return {
        "message": "File uploaded successfully",
        "file_name": file.filename,
        "file_path": file_path
    }


@router.get("/{customer_id}")
def get_uploaded_files(
        customer_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(FileUpload).filter(
        FileUpload.customer_id == customer_id
    ).all()