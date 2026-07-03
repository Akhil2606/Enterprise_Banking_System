from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.core.permissions import require_roles

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get("/me")
def get_profile(
        current_user=Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role.name
    }


@router.get("/admin-dashboard")
def admin_dashboard(
        current_user=Depends(
            require_roles(
                ["SUPER_ADMIN", "ADMIN"]
            )
        )
):
    return {
        "message": "Welcome Admin"
    }