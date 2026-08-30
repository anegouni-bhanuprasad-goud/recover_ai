from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_role
from app.models.employee import Employee, UserRole
from app.schemas.admin import (
    EmployeeCreate,
    EmployeeResponse,
    EmployeeUpdate,
)
from app.services.auth_service import hash_password


router = APIRouter(
    prefix="/api/admin",
    tags=["Admin - Access Control"],
)


admin_required = require_role(UserRole.ADMIN)

@router.post(
    "/admins",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_admin(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_admin: Employee = Depends(admin_required),
):
    existing_email = (
        db.query(Employee)
        .filter(Employee.email == employee_data.email)
        .first()
    )

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An employee with this email already exists",
        )

    existing_code = (
        db.query(Employee)
        .filter(
            Employee.employee_code
            == employee_data.employee_code
        )
        .first()
    )

    if existing_code:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employee code already exists",
        )

    employee = Employee(
        employee_code=employee_data.employee_code,
        first_name=employee_data.first_name,
        last_name=employee_data.last_name,
        email=employee_data.email,
        phone=employee_data.phone,
        password_hash=hash_password(
            employee_data.password
        ),
        role=UserRole.ADMIN,
        is_active=True,
    )

    db.add(employee)
    db.commit()
    db.refresh(employee)

    return employee

@router.get(
    "/admins/search",
    response_model=EmployeeResponse,
)
def search_admin_by_email(
    email: str,
    db: Session = Depends(get_db),
    current_admin: Employee = Depends(admin_required),
):
    employee = (
        db.query(Employee)
        .filter(
            Employee.email == email,
            Employee.role == UserRole.ADMIN,
        )
        .first()
    )

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin not found",
        )

    return employee

@router.put(
    "/admins/{employee_id}",
    response_model=EmployeeResponse,
)
def update_admin(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_admin: Employee = Depends(admin_required),
):
    employee = (
        db.query(Employee)
        .filter(
            Employee.id == employee_id,
            Employee.role == UserRole.ADMIN,
        )
        .first()
    )

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin not found",
        )

    if employee_id == current_admin.id:
        if employee_data.is_active is False:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot deactivate your own account",
            )

    if employee_data.email is not None:

        existing_email = (
            db.query(Employee)
            .filter(
                Employee.email == employee_data.email,
                Employee.id != employee_id,
            )
            .first()
        )

        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already exists",
            )

        employee.email = employee_data.email

    if employee_data.employee_code is not None:

        existing_code = (
            db.query(Employee)
            .filter(
                Employee.employee_code
                == employee_data.employee_code,
                Employee.id != employee_id,
            )
            .first()
        )

        if existing_code:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Employee code already exists",
            )

        employee.employee_code = employee_data.employee_code

    if employee_data.first_name is not None:
        employee.first_name = employee_data.first_name

    if employee_data.last_name is not None:
        employee.last_name = employee_data.last_name

    if employee_data.phone is not None:
        employee.phone = employee_data.phone

    if employee_data.password is not None:
        employee.password_hash = hash_password(
            employee_data.password
        )

    if employee_data.is_active is not None:
        employee.is_active = employee_data.is_active

    db.commit()
    db.refresh(employee)

    return employee

@router.delete(
    "/admins/{employee_id}",
    response_model=EmployeeResponse,
)
def delete_admin(
    employee_id: int,
    db: Session = Depends(get_db),
    current_admin: Employee = Depends(admin_required),
):
    employee = (
        db.query(Employee)
        .filter(
            Employee.id == employee_id,
            Employee.role == UserRole.ADMIN,
        )
        .first()
    )

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin not found",
        )

    if employee.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot delete your own account",
        )

    employee.is_active = False

    db.commit()
    db.refresh(employee)

    return employee

role = UserRole.MANAGER

@router.post(
    "/managers",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_manager(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_admin: Employee = Depends(admin_required),
):
    existing_email = (
        db.query(Employee)
        .filter(Employee.email == employee_data.email)
        .first()
    )

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An employee with this email already exists",
        )

    existing_code = (
        db.query(Employee)
        .filter(
            Employee.employee_code
            == employee_data.employee_code
        )
        .first()
    )

    if existing_code:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employee code already exists",
        )

    employee = Employee(
        employee_code=employee_data.employee_code,
        first_name=employee_data.first_name,
        last_name=employee_data.last_name,
        email=employee_data.email,
        phone=employee_data.phone,
        password_hash=hash_password(
            employee_data.password
        ),
        role=UserRole.MANAGER,
        is_active=True,
    )

    db.add(employee)
    db.commit()
    db.refresh(employee)

    return employee

@router.put(
    "/managers/{employee_id}",
    response_model=EmployeeResponse,
)
def update_manager(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_admin: Employee = Depends(admin_required),
):
    employee = (
        db.query(Employee)
        .filter(
            Employee.id == employee_id,
            Employee.role == UserRole.MANAGER,
        )
        .first()
    )

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manager not found",
        )

    if employee_data.email is not None:

        existing_email = (
            db.query(Employee)
            .filter(
                Employee.email == employee_data.email,
                Employee.id != employee_id,
            )
            .first()
        )

        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already exists",
            )

        employee.email = employee_data.email

    if employee_data.employee_code is not None:

        existing_code = (
            db.query(Employee)
            .filter(
                Employee.employee_code
                == employee_data.employee_code,
                Employee.id != employee_id,
            )
            .first()
        )

        if existing_code:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Employee code already exists",
            )

        employee.employee_code = employee_data.employee_code

    if employee_data.first_name is not None:
        employee.first_name = employee_data.first_name

    if employee_data.last_name is not None:
        employee.last_name = employee_data.last_name

    if employee_data.phone is not None:
        employee.phone = employee_data.phone

    if employee_data.password is not None:
        employee.password_hash = hash_password(
            employee_data.password
        )

    if employee_data.is_active is not None:
        employee.is_active = employee_data.is_active

    db.commit()
    db.refresh(employee)

    return employee

@router.delete(
    "/managers/{employee_id}",
    response_model=EmployeeResponse,
)
def delete_manager(
    employee_id: int,
    db: Session = Depends(get_db),
    current_admin: Employee = Depends(admin_required),
):
    employee = (
        db.query(Employee)
        .filter(
            Employee.id == employee_id,
            Employee.role == UserRole.MANAGER,
        )
        .first()
    )

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manager not found",
        )

    employee.is_active = False

    db.commit()
    db.refresh(employee)

    return employee

@router.get(
    "/managers/search",
    response_model=EmployeeResponse,
)
def search_manager_by_email(
    email: str,
    db: Session = Depends(get_db),
    current_admin: Employee = Depends(admin_required),
):
    employee = (
        db.query(Employee)
        .filter(
            Employee.email == email,
            Employee.role == UserRole.MANAGER,
        )
        .first()
    )

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manager not found",
        )

    return employee
