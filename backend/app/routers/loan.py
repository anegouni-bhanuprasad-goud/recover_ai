from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_role
from app.models.customer import Customer
from app.models.employee import Employee, UserRole
from app.models.loan import Loan, LoanRecommendation
from app.schemas.loan import LoanCreate, LoanResponse, LoanUpdate

router = APIRouter(
    prefix="/api/manager",
    tags=["Manager - Loans"],
)

manager_required = require_role(UserRole.MANAGER)


def _compute_engineered_features(loan: Loan) -> None:
    """Compute engineered features in-place on a Loan ORM object."""
    if loan.annual_inc and loan.annual_inc > 0:
        if loan.loan_to_income is None:
            loan.loan_to_income = loan.loan_amnt / loan.annual_inc
        if loan.installment_to_income is None:
            loan.installment_to_income = (
                loan.installment / loan.annual_inc
            )
        if loan.revol_bal_to_income is None:
            loan.revol_bal_to_income = loan.revol_bal / loan.annual_inc
        if loan.total_bal_to_income is None:
            tot_bal = loan.tot_cur_bal if loan.tot_cur_bal else 0
            loan.total_bal_to_income = tot_bal / loan.annual_inc

    if loan.has_previous_delinq is None:
        loan.has_previous_delinq = (
            1 if loan.mths_since_last_delinq is not None else 0
        )

    if loan.emp_length_missing is None:
        loan.emp_length_missing = (
            1 if loan.emp_length_years is None else 0
        )


# ---------------------------------------------------------------
# Create
# ---------------------------------------------------------------

@router.post(
    "/loans",
    response_model=LoanResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_loan(
    loan_data: LoanCreate,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    # Validate customer belongs to this manager
    customer = (
        db.query(Customer)
        .filter(
            Customer.id == loan_data.customer_id,
            Customer.manager_id == current_manager.id,
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found or not assigned to you",
        )

    # Check for duplicate loan_code
    existing = (
        db.query(Loan)
        .filter(Loan.loan_code == loan_data.loan_code)
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Loan code already exists",
        )

    loan = Loan(
        **loan_data.model_dump(),
        manager_id=current_manager.id,
    )

    # Compute engineered features
    _compute_engineered_features(loan)

    db.add(loan)
    db.commit()
    db.refresh(loan)

    return loan


# ---------------------------------------------------------------
# List
# ---------------------------------------------------------------

@router.get(
    "/loans",
    response_model=list[LoanResponse],
)
def list_loans(
    customer_id: int | None = None,
    loan_status: str | None = None,
    recommendation: str | None = None,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    query = db.query(Loan).filter(
        Loan.manager_id == current_manager.id,
    )

    if customer_id is not None:
        query = query.filter(Loan.customer_id == customer_id)
    if loan_status is not None:
        query = query.filter(Loan.status == loan_status)
    if recommendation is not None:
        query = query.filter(
            Loan.recommendation == recommendation,
        )

    return query.all()


# ---------------------------------------------------------------
# Get by ID
# ---------------------------------------------------------------

@router.get(
    "/loans/{loan_id}",
    response_model=LoanResponse,
)
def get_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    loan = (
        db.query(Loan)
        .filter(
            Loan.id == loan_id,
            Loan.manager_id == current_manager.id,
        )
        .first()
    )

    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    return loan


# ---------------------------------------------------------------
# Update
# ---------------------------------------------------------------

@router.put(
    "/loans/{loan_id}",
    response_model=LoanResponse,
)
def update_loan(
    loan_id: int,
    loan_data: LoanUpdate,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    loan = (
        db.query(Loan)
        .filter(
            Loan.id == loan_id,
            Loan.manager_id == current_manager.id,
        )
        .first()
    )

    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    # Check loan_code uniqueness if being changed
    if loan_data.loan_code is not None:
        existing = (
            db.query(Loan)
            .filter(
                Loan.loan_code == loan_data.loan_code,
                Loan.id != loan_id,
            )
            .first()
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Loan code already exists",
            )

    # Apply updates
    update_dict = loan_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(loan, field, value)

    # Recompute engineered features if financial fields changed
    financial_fields = {
        "loan_amnt", "annual_inc", "installment",
        "revol_bal", "tot_cur_bal", "mths_since_last_delinq",
        "emp_length_years",
    }
    if financial_fields & update_dict.keys():
        # Reset computed fields so they get recomputed
        loan.loan_to_income = None
        loan.installment_to_income = None
        loan.revol_bal_to_income = None
        loan.total_bal_to_income = None
        loan.has_previous_delinq = None
        loan.emp_length_missing = None
        _compute_engineered_features(loan)

    db.commit()
    db.refresh(loan)

    return loan


# ---------------------------------------------------------------
# Delete (soft-delete by setting status)
# ---------------------------------------------------------------

@router.delete(
    "/loans/{loan_id}",
    response_model=LoanResponse,
)
def delete_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    loan = (
        db.query(Loan)
        .filter(
            Loan.id == loan_id,
            Loan.manager_id == current_manager.id,
        )
        .first()
    )

    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found",
        )

    loan.status = "CLOSED"

    db.commit()
    db.refresh(loan)

    return loan
