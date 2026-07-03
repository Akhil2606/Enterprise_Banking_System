from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from fastapi import Request
from app.models.login_history import LoginHistory

from app.core.rate_limiter import limiter

from app.schemas.auth import (
    UserRegister,
    UserLogin,
    TokenResponse,
    RefreshTokenRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    VerifyOTPRequest,
    EnableMFARequest
)
from app.services.auth_service import AuthService
from app.utils.otp import generate_otp
from datetime import datetime, timedelta
from app.core.dependencies import get_current_user
from app.utils.audit import create_audit_log

from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_access_token,
    create_reset_token,
    hash_password
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register")
def register(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):

    user = AuthService.register_user(
        db,
        user_data
    )

    if not user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    return {
        "message": "User registered successfully"
    }


@router.post("/login")
@limiter.limit("3/minute")
def login(
    request: Request,
    login_data: UserLogin,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    if not user:

        history = LoginHistory(
            user_id=None,
            ip_address=request.client.host,
            status="FAILED"
        )

        db.add(history)
        db.commit()

        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    if user.account_locked:
        raise HTTPException(
            status_code=403,
            detail="Account locked. Contact admin."
        )

    if not verify_password(
        login_data.password,
        user.hashed_password
    ):

        user.failed_login_attempts += 1

        if user.failed_login_attempts >= 3:
            user.account_locked = True

        history = LoginHistory(
            user_id=user.id,
            ip_address=request.client.host,
            status="FAILED"
        )

        db.add(history)
        db.commit()

        create_audit_log(
            db,
            user.id,
            "FAILED LOGIN",
            request.client.host
        )

        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    user.failed_login_attempts = 0

    history = LoginHistory(
        user_id=user.id,
        ip_address=request.client.host,
        status="SUCCESS"
    )

    db.add(history)
    db.commit()

    create_audit_log(
        db,
        user.id,
        "SUCCESSFUL LOGIN",
        request.client.host
    )

    if user.mfa_enabled:

        otp = generate_otp()

        user.otp = otp
        user.otp_expiry = datetime.utcnow() + timedelta(minutes=5)

        db.commit()

        return {
            "message": "OTP sent successfully",
            "email": user.email,
            "otp": otp
        }

    access_token = create_access_token(
        {
            "sub": str(user.id),
            "role": user.role.name
        }
    )

    refresh_token = create_refresh_token(
        {
            "sub": str(user.id)
        }
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/refresh")
def refresh_access_token(
    request: RefreshTokenRequest
):

    payload = verify_access_token(
        request.refresh_token
    )

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid refresh token"
        )

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=401,
            detail="Invalid token type"
        )

    new_access_token = create_access_token(
        {
            "sub": payload.get("sub")
        }
    )

    return {
        "access_token": new_access_token,
        "token_type": "bearer"
    }

@router.post("/forgot-password")
def forgot_password(
        request: ForgotPasswordRequest,
        db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == request.email
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    reset_token = create_reset_token(
        {
            "sub": str(user.id)
        }
    )

    user.reset_token = reset_token

    db.commit()

    return {
        "message": "Reset token generated successfully",
        "reset_token": reset_token
    }

@router.post("/reset-password")
def reset_password(
        request: ResetPasswordRequest,
        db: Session = Depends(get_db)
):

    payload = verify_access_token(
        request.token
    )

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    user = db.query(User).filter(
        User.id == int(payload.get("sub"))
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    user.hashed_password = hash_password(
        request.new_password
    )

    user.reset_token = None

    db.commit()

    return {
        "message": "Password reset successfully"
    }

@router.post("/verify-otp")
def verify_otp(
        request: VerifyOTPRequest,
        db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == request.email
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.otp != request.otp:
        raise HTTPException(
            status_code=400,
            detail="Invalid OTP"
        )

    if datetime.utcnow() > user.otp_expiry:
        raise HTTPException(
            status_code=400,
            detail="OTP expired"
        )

    access_token = create_access_token(
        {
            "sub": str(user.id),
            "role": user.role.name
        }
    )

    refresh_token = create_refresh_token(
        {
            "sub": str(user.id)
        }
    )

    user.otp = None
    user.otp_expiry = None

    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.put("/mfa")
def manage_mfa(
        request: EnableMFARequest,
        current_user=Depends(get_current_user),
        db: Session = Depends(get_db)
):

    current_user.mfa_enabled = request.enable

    db.commit()

    status_message = (
        "enabled"
        if request.enable
        else "disabled"
    )

    return {
        "message": f"MFA {status_message} successfully"
    }