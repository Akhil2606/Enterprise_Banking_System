from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles
from app.core.dependencies import get_current_user

from app.models.notification import Notification
from app.models.user import User

from app.schemas.notification import (
    NotificationRequest,
    EmailNotificationRequest,
    SMSNotificationRequest,
    PushNotificationRequest
)

from app.utils.notification_service import (
    send_email_mock,
    send_sms_mock,
    send_push_notification_mock
)

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


@router.post("/")
def create_notification(
        notification_data: NotificationRequest,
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

    user = db.query(User).filter(
        User.id == notification_data.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    notification = Notification(
        user_id=notification_data.user_id,
        title=notification_data.title,
        message=notification_data.message
    )

    db.add(notification)
    db.commit()

    return {
        "message": "Notification created successfully"
    }


@router.get("/{user_id}")
def get_user_notifications(
        user_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(Notification).filter(
        Notification.user_id == user_id
    ).all()


@router.put("/{notification_id}/read")
def mark_notification_as_read(
        notification_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    notification = db.query(Notification).filter(
        Notification.id == notification_id
    ).first()

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    notification.is_read = True

    db.commit()

    return {
        "message": "Notification marked as read"
    }

@router.post("/email")
def send_email_notification(
        email_data: EmailNotificationRequest,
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

    user = db.query(User).filter(
        User.id == email_data.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    response = send_email_mock(
        user.email,
        email_data.subject,
        email_data.message
    )

    notification = Notification(
        user_id=user.id,
        title=email_data.subject,
        message=email_data.message
    )

    db.add(notification)
    db.commit()

    return {
        "message": "Email notification sent successfully",
        "details": response
    }

@router.post("/sms")
def send_sms_notification(
        sms_data: SMSNotificationRequest,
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

    user = db.query(User).filter(
        User.id == sms_data.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    response = send_sms_mock(
        user.phone_number,
        sms_data.message
    )

    notification = Notification(
        user_id=user.id,
        title="SMS Notification",
        message=sms_data.message
    )

    db.add(notification)
    db.commit()

    return {
        "message": "SMS notification sent successfully",
        "details": response
    }

@router.post("/push")
def send_push_notification(
        push_data: PushNotificationRequest,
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

    user = db.query(User).filter(
        User.id == push_data.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    response = send_push_notification_mock(
        user.id,
        push_data.title,
        push_data.message
    )

    notification = Notification(
        user_id=user.id,
        title=push_data.title,
        message=push_data.message
    )

    db.add(notification)
    db.commit()

    return {
        "message": "Push notification sent successfully",
        "details": response
    }