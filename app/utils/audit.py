from app.models.audit_log import AuditLog


def create_audit_log(
        db,
        user_id,
        action,
        ip_address
):

    audit = AuditLog(
        user_id=user_id,
        action=action,
        ip_address=ip_address
    )

    db.add(audit)
    db.commit()