from pydantic import BaseModel


class NotificationRequest(BaseModel):
    user_id: int
    title: str
    message: str

class EmailNotificationRequest(BaseModel):
    user_id: int
    subject: str
    message: str


class SMSNotificationRequest(BaseModel):
    user_id: int
    message: str

class PushNotificationRequest(BaseModel):
    user_id: int
    title: str
    message: str