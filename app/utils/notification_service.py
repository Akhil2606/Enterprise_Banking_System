def send_email_mock(
        email: str,
        subject: str,
        message: str
):

    return {
        "status": "SUCCESS",
        "channel": "EMAIL",
        "recipient": email,
        "subject": subject,
        "message": message
    }


def send_sms_mock(
        phone_number: str,
        message: str
):

    return {
        "status": "SUCCESS",
        "channel": "SMS",
        "recipient": phone_number,
        "message": message
    }

def send_push_notification_mock(
        user_id: int,
        title: str,
        message: str
):

    return {
        "status": "SUCCESS",
        "channel": "PUSH",
        "user_id": user_id,
        "title": title,
        "message": message
    }