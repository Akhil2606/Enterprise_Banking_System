from fastapi import FastAPI

from app.core.database import engine, Base
from app.models import user, role

from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler

from app.core.rate_limiter import limiter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.users import router as user_router
from app.models import user, role, login_history, audit_log, customer, customer_kyc, address, nominee, customer_document, account, joint_account, fixed_deposit, recurring_deposit, transaction, beneficiary, scheduled_transfer, loan, loan_repayment, card, branch, attendance, leave, payroll, notification, file_upload
from app.api.v1.endpoints.audit import router as audit_router
from app.api.v1.endpoints.customers import router as customer_router
from app.api.v1.endpoints.accounts import router as account_router
from app.api.v1.endpoints.transactions import router as transaction_router
from app.api.v1.endpoints.loans import router as loan_router
from app.api.v1.endpoints.cards import router as card_router
from app.api.v1.endpoints.branches import router as branch_router
from app.api.v1.endpoints.employees import router as employee_router
from app.api.v1.endpoints.attendance import router as attendance_router
from app.api.v1.endpoints.leaves import router as leave_router
from app.api.v1.endpoints.payroll import router as payroll_router
from app.api.v1.endpoints.notifications import router as notification_router
from app.api.v1.endpoints.dashboard import router as dashboard_router
from app.api.v1.endpoints.security import router as security_router
from app.api.v1.endpoints.files import router as file_router
from app.api.v1.endpoints.reports import router as report_router


app = FastAPI(
    title="Enterprise Banking Management System",
    version="1.0.0"
)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

app.add_middleware(
    SlowAPIMiddleware
)

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(audit_router)
app.include_router(customer_router)
app.include_router(account_router)
app.include_router(transaction_router)
app.include_router(loan_router)
app.include_router(card_router)
app.include_router(branch_router)
app.include_router(employee_router)
app.include_router(attendance_router)
app.include_router(leave_router)
app.include_router(payroll_router)
app.include_router(notification_router)
app.include_router(dashboard_router)
app.include_router(security_router)
app.include_router(file_router)
app.include_router(report_router)


@app.get("/")
def home():
    return {
        "message": "Enterprise Banking Management System API Running Successfully"
    }