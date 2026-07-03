from fastapi import (
    APIRouter,
    Depends
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles

from app.models.audit_log import AuditLog
from app.models.login_history import LoginHistory

router = APIRouter(
    prefix="/security",
    tags=["Security"]
)


@router.get("/audit-logs")
def get_audit_logs(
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

    return db.query(
        AuditLog
    ).order_by(
        AuditLog.created_at.desc()
    ).all()


@router.get("/login-history")
def get_login_history(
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

    return db.query(
        LoginHistory
    ).order_by(
        LoginHistory.created_at.desc()
    ).all()