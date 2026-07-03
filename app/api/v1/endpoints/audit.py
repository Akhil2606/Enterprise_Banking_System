from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles
from app.models.audit_log import AuditLog

router = APIRouter(
    prefix="/audit",
    tags=["Audit Logs"]
)


@router.get("/")
def get_audit_logs(
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(["SUPER_ADMIN", "ADMIN"])
        )
):

    logs = db.query(AuditLog).all()

    return logs