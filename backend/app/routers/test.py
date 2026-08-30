from fastapi import APIRouter, Depends

from app.dependencies import require_role
from app.models.employee import Employee, UserRole


router = APIRouter(
    prefix="/api/test",
    tags=["Authorization Test"],
)


@router.get("/admin")
def admin_test(
    current_user: Employee = Depends(
        require_role(UserRole.ADMIN)
    ),
):
    return {
        "message": "Welcome Admin",
        "user": current_user.email,
    }


@router.get("/manager")
def manager_test(
    current_user: Employee = Depends(
        require_role(UserRole.MANAGER)
    ),
):
    return {
        "message": "Welcome Manager",
        "user": current_user.email,
    }


@router.get("/agent")
def agent_test(
    current_user: Employee = Depends(
        require_role(UserRole.RECOVERY_AGENT)
    ),
):
    return {
        "message": "Welcome Recovery Agent",
        "user": current_user.email,
    }