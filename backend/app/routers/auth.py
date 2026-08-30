from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user
from app.database import get_db
from app.models.employee import Employee
from app.models.login_log import LoginLog
from app.schemas.auth import LoginRequest, LoginResponse, UserResponse
from app.services.auth_service import (
    create_access_token,
    verify_password,
)


from jose import JWTError, jwt
from app.config import settings
from app.models.login_log import LoginLog
from app.models.revoked_token import RevokedToken


from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.models.revoked_token import RevokedToken
from app.schemas.auth import LogoutResponse

security = HTTPBearer()


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
)


@router.post(
    "/login",
    response_model=LoginResponse,
)
def login(
    login_data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    employee = (
        db.query(Employee)
        .filter(Employee.email == login_data.email)
        .first()
    )

    # Employee doesn't exist
    if not employee:
        login_log = LoginLog(
            employee_id=None,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
            success=False,
            failure_reason="Invalid email or password",
        )

        # We cannot insert this because employee_id is currently
        # non-nullable. We will handle this below.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Employee account disabled
    if not employee.is_active:
        login_log = LoginLog(
            employee_id=employee.id,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
            success=False,
            failure_reason="Account is inactive",
        )

        db.add(login_log)
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive",
        )

    # Invalid password
    if not verify_password(
        login_data.password,
        employee.password_hash,
    ):
        login_log = LoginLog(
            employee_id=employee.id,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
            success=False,
            failure_reason="Invalid email or password",
        )

        db.add(login_log)
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # Successful login
    employee.last_login_at = datetime.now(timezone.utc)

    login_log = LoginLog(
        employee_id=employee.id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        success=True,
    )

    db.add(login_log)
    db.commit()
    db.refresh(employee)

    access_token = create_access_token(
        {
            "sub": str(employee.id),
            "employee_code": employee.employee_code,
            "role": employee.role.value,
        }
    )

    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(
            id=employee.id,
            employee_code=employee.employee_code,
            first_name=employee.first_name,
            last_name=employee.last_name,
            email=employee.email,
            role=employee.role.value,
        ),
    )

@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: Employee = Depends(get_current_user),
):
    return UserResponse(
        id=current_user.id,
        employee_code=current_user.employee_code,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        email=current_user.email,
        role=current_user.role.value,
    )

@router.post(
    "/logout",
    response_model=LogoutResponse,
)
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    jti = payload.get("jti")
    exp = payload.get("exp")

    if not jti or not exp:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    revoked_token = RevokedToken(
        jti=jti,
        expires_at=datetime.fromtimestamp(
            exp,
            tz=timezone.utc,
        ).replace(tzinfo=None),
    )

    db.add(revoked_token)

    # Find the current login session
    login_log = (
        db.query(LoginLog)
        .filter(
            LoginLog.employee_id == current_user.id,
            LoginLog.success == True,
            LoginLog.logout_time.is_(None),
        )
        .order_by(LoginLog.login_time.desc())
        .first()
    )

    if login_log:
        login_log.logout_time = datetime.now(timezone.utc)

    db.commit()

    return {
        "message": "Successfully logged out",
    }