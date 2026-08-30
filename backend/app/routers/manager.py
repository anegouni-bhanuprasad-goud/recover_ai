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

from app.models.customer import Customer
from app.schemas.manager import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
)


router = APIRouter(
    prefix="/api/manager",
    tags=["Manager - Recovery Agents"],
)


manager_required = require_role(UserRole.MANAGER)

@router.post(
    "/agents",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_recovery_agent(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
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
        role=UserRole.RECOVERY_AGENT,
        is_active=True,
    )

    db.add(employee)
    db.commit()
    db.refresh(employee)

    return employee

@router.get(
    "/agents/search",
    response_model=EmployeeResponse,
)
def search_recovery_agent(
    email: str,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    employee = (
        db.query(Employee)
        .filter(
            Employee.email == email,
            Employee.role == UserRole.RECOVERY_AGENT,
        )
        .first()
    )

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recovery agent not found",
        )

    return employee

@router.put(
    "/agents/{employee_id}",
    response_model=EmployeeResponse,
)
def update_recovery_agent(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    employee = (
        db.query(Employee)
        .filter(
            Employee.id == employee_id,
            Employee.role == UserRole.RECOVERY_AGENT,
        )
        .first()
    )

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recovery agent not found",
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
    "/agents/{employee_id}",
    response_model=EmployeeResponse,
)
def delete_recovery_agent(
    employee_id: int,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    employee = (
        db.query(Employee)
        .filter(
            Employee.id == employee_id,
            Employee.role == UserRole.RECOVERY_AGENT,
        )
        .first()
    )

    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recovery agent not found",
        )

    employee.is_active = False

    db.commit()
    db.refresh(employee)

    return employee


# Customers creation 

@router.post(
    "/customers",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    existing_code = (
        db.query(Customer)
        .filter(
            Customer.customer_code == customer_data.customer_code
        )
        .first()
    )

    if existing_code:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Customer code already exists",
        )

    existing_phone = (
        db.query(Customer)
        .filter(
            Customer.phone == customer_data.phone
        )
        .first()
    )

    if existing_phone:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Phone number already exists",
        )

    customer = Customer(
        customer_code=customer_data.customer_code,
        first_name=customer_data.first_name,
        last_name=customer_data.last_name,
        phone=customer_data.phone,
        email=customer_data.email,
        date_of_birth=customer_data.date_of_birth,
        manager_id=current_manager.id,
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer

@router.get(
    "/customers/search",
    response_model=CustomerResponse,
)
def search_customer(
    email: str,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    customer = (
        db.query(Customer)
        .filter(
            Customer.email == email,
            Customer.manager_id == current_manager.id,
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

    return customer

@router.put(
    "/customers/{customer_id}",
    response_model=CustomerResponse,
)
def update_customer(
    customer_id: int,
    customer_data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    customer = (
        db.query(Customer)
        .filter(
            Customer.id == customer_id,
            Customer.manager_id == current_manager.id,
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

    if customer_data.customer_code is not None:
        existing_code = (
            db.query(Customer)
            .filter(
                Customer.customer_code
                == customer_data.customer_code,
                Customer.id != customer_id,
            )
            .first()
        )

        if existing_code:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Customer code already exists",
            )

        customer.customer_code = customer_data.customer_code

    if customer_data.phone is not None:
        existing_phone = (
            db.query(Customer)
            .filter(
                Customer.phone == customer_data.phone,
                Customer.id != customer_id,
            )
            .first()
        )

        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Phone number already exists",
            )

        customer.phone = customer_data.phone

    if customer_data.first_name is not None:
        customer.first_name = customer_data.first_name

    if customer_data.last_name is not None:
        customer.last_name = customer_data.last_name

    if customer_data.email is not None:
        customer.email = customer_data.email

    if customer_data.date_of_birth is not None:
        customer.date_of_birth = customer_data.date_of_birth

    db.commit()
    db.refresh(customer)

    return customer

@router.delete(
    "/customers/{customer_id}",
    response_model=CustomerResponse,
)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    customer = (
        db.query(Customer)
        .filter(
            Customer.id == customer_id,
            Customer.manager_id == current_manager.id,
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found",
        )

    if customer.loans:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Customer cannot be deleted because "
                "associated loans exist"
            ),
        )

    db.delete(customer)
    db.commit()

    return customer