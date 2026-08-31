import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_role
from app.models.employee import Employee, UserRole
from app.models.loan import Loan, LoanRecommendation
from app.schemas.ml import (
    PredictionBatchItem,
    PredictionBatchResponse,
    PredictionResponse,
)
from app.services.ml_service import MLService

logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/ml",
    tags=["ML - Default Prediction"],
)

manager_required = require_role(UserRole.MANAGER)


# ---------------------------------------------------------------
# Single prediction
# ---------------------------------------------------------------

@router.post(
    "/predict/{loan_id}",
    response_model=PredictionResponse,
)
def predict_default(
    loan_id: int,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    """
    Run the XGBoost loan default prediction model on a loan.

    Returns the default probability, predicted class, and recommendation.
    Also saves the score and recommendation back to the loan record.
    """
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

    try:
        service = MLService.get_instance()
        result = service.predict_for_loan(loan)
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"ML model not available: {str(e)}",
        )
    except Exception as e:
        logger.exception(f"ML prediction failed for loan {loan_id}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}",
        )

    # Persist score and recommendation to DB
    loan.loan_default_score = result["probability"]
    loan.recommendation = LoanRecommendation(result["recommendation"])
    db.commit()
    db.refresh(loan)

    return PredictionResponse(
        loan_id=loan.id,
        loan_code=loan.loan_code,
        **result,
    )


# ---------------------------------------------------------------
# Batch prediction (all loans for a customer)
# ---------------------------------------------------------------

@router.post(
    "/predict/batch/customer/{customer_id}",
    response_model=PredictionBatchResponse,
)
def predict_batch_for_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_manager: Employee = Depends(manager_required),
):
    """
    Run ML prediction on all loans for a specific customer.
    Saves results to each loan record.
    """
    loans = (
        db.query(Loan)
        .filter(
            Loan.customer_id == customer_id,
            Loan.manager_id == current_manager.id,
        )
        .all()
    )

    if not loans:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No loans found for this customer",
        )

    try:
        service = MLService.get_instance()
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"ML model not available: {str(e)}",
        )

    results = []
    total_defaults = 0
    total_non_defaults = 0

    for loan in loans:
        try:
            prediction = service.predict_for_loan(loan)

            # Persist
            loan.loan_default_score = prediction["probability"]
            loan.recommendation = LoanRecommendation(
                prediction["recommendation"]
            )

            if prediction["predicted_class"] == 1:
                total_defaults += 1
            else:
                total_non_defaults += 1

            results.append(
                PredictionBatchItem(
                    loan_id=loan.id,
                    loan_code=loan.loan_code,
                    probability=prediction["probability"],
                    prediction=prediction["prediction"],
                    recommendation=prediction["recommendation"],
                )
            )
        except Exception as e:
            logger.error(
                f"Prediction failed for loan {loan.id}: {e}"
            )
            results.append(
                PredictionBatchItem(
                    loan_id=loan.id,
                    loan_code=loan.loan_code,
                    probability=0.0,
                    prediction="ERROR",
                    recommendation="Human agent",
                    error=str(e),
                )
            )

    db.commit()

    return PredictionBatchResponse(
        results=results,
        total_processed=len(results),
        total_defaults=total_defaults,
        total_non_defaults=total_non_defaults,
    )
