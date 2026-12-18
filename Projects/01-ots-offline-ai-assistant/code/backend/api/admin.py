from fastapi import APIRouter, Depends

from backend.core.permissions import require_admin


router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
)


@router.get("/dashboard")
def admin_dashboard(
    current_user=Depends(require_admin),
):

    return {
        "message": "Welcome to the admin dashboard",
        "username": current_user.username,
        "role": current_user.role,
    }
