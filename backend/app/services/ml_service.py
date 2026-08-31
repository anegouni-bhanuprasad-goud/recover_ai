"""
Service layer for ML-based loan default prediction.

Wraps the XGBoost model from ml_model_loading/ into a singleton
service that can be called from FastAPI endpoints.
"""

import json
import logging
from pathlib import Path
from typing import Optional

import joblib
import pandas as pd
from xgboost import XGBClassifier

from app.models.loan import Loan

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------
# Paths – relative to the project root
# ---------------------------------------------------------------

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_ML_MODEL_DIR = _PROJECT_ROOT / "ml_model_loading" / "models"

_XGB_MODEL_PATH = _ML_MODEL_DIR / "xgboost_final.json"
_PREPROCESSOR_PATH = _ML_MODEL_DIR / "preprocessor_final.joblib"
_THRESHOLD_PATH = _ML_MODEL_DIR / "threshold.json"


# ---------------------------------------------------------------
# Feature list (must match training order exactly)
# ---------------------------------------------------------------

MODEL_FEATURES = [
    "loan_amnt",
    "term_months",
    "int_rate",
    "installment",
    "purpose",
    "application_type",
    "annual_inc",
    "dti",
    "emp_length_years",
    "home_ownership",
    "verification_status",
    "pub_rec",
    "pub_rec_bankruptcies",
    "tax_liens",
    "acc_now_delinq",
    "delinq_2yrs",
    "delinq_amnt",
    "mths_since_last_delinq",
    "collections_12_mths_ex_med",
    "chargeoff_within_12_mths",
    "num_accts_ever_120_pd",
    "num_tl_30dpd",
    "num_tl_90g_dpd_24m",
    "revol_bal",
    "revol_util",
    "bc_util",
    "avg_cur_bal",
    "tot_cur_bal",
    "total_bal_ex_mort",
    "total_bc_limit",
    "percent_bc_gt_75",
    "open_acc",
    "total_acc",
    "mort_acc",
    "pct_tl_nvr_dlq",
    "inq_last_6mths",
    "acc_open_past_24mths",
    "credit_history_years",
    "loan_to_income",
    "installment_to_income",
    "revol_bal_to_income",
    "total_bal_to_income",
    "has_previous_delinq",
    "emp_length_missing",
]


# ---------------------------------------------------------------
# Singleton ML service
# ---------------------------------------------------------------


class MLService:
    """
    Lazy-loaded singleton for the XGBoost loan default model.

    Usage:
        service = MLService.get_instance()
        result = service.predict_for_loan(loan)
    """

    _instance: Optional["MLService"] = None

    def __init__(self):
        self._preprocessor = None
        self._model = None
        self._threshold = 0.5
        self._loaded = False

    @classmethod
    def get_instance(cls) -> "MLService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _load(self):
        """Load model artifacts from disk (once)."""
        if self._loaded:
            return

        if not _XGB_MODEL_PATH.exists():
            raise FileNotFoundError(
                f"XGBoost model not found: {_XGB_MODEL_PATH}"
            )
        if not _PREPROCESSOR_PATH.exists():
            raise FileNotFoundError(
                f"Preprocessor not found: {_PREPROCESSOR_PATH}"
            )
        if not _THRESHOLD_PATH.exists():
            raise FileNotFoundError(
                f"Threshold file not found: {_THRESHOLD_PATH}"
            )

        logger.info("Loading ML model artifacts...")

        self._preprocessor = joblib.load(_PREPROCESSOR_PATH)

        self._model = XGBClassifier()
        self._model.load_model(str(_XGB_MODEL_PATH))

        with open(_THRESHOLD_PATH, "r") as f:
            self._threshold = float(json.load(f)["threshold"])

        self._loaded = True
        logger.info(
            f"ML model loaded (threshold={self._threshold:.4f})"
        )

    def _loan_to_dataframe(self, loan: Loan) -> pd.DataFrame:
        """
        Extract features from a Loan ORM object into a DataFrame
        matching the model's expected input.
        """
        data = {
            "loan_amnt": loan.loan_amnt,
            "term_months": loan.term_months,
            "int_rate": loan.int_rate,
            "installment": loan.installment,
            "purpose": loan.purpose,
            "application_type": loan.application_type,
            "annual_inc": loan.annual_inc,
            "dti": loan.dti,
            "emp_length_years": loan.emp_length_years,
            "home_ownership": loan.home_ownership,
            "verification_status": loan.verification_status,
            "pub_rec": loan.pub_rec,
            "pub_rec_bankruptcies": loan.pub_rec_bankruptcies,
            "tax_liens": loan.tax_liens,
            "acc_now_delinq": loan.acc_now_delinq,
            "delinq_2yrs": loan.delinq_2yrs,
            "delinq_amnt": loan.delinq_amnt,
            "mths_since_last_delinq": loan.mths_since_last_delinq,
            "collections_12_mths_ex_med": loan.collections_12_mths_ex_med,
            "chargeoff_within_12_mths": loan.chargeoff_within_12_mths,
            "num_accts_ever_120_pd": loan.num_accts_ever_120_pd,
            "num_tl_30dpd": loan.num_tl_30dpd,
            "num_tl_90g_dpd_24m": loan.num_tl_90g_dpd_24m,
            "revol_bal": loan.revol_bal,
            "revol_util": loan.revol_util,
            "bc_util": loan.bc_util,
            "avg_cur_bal": loan.avg_cur_bal,
            "tot_cur_bal": loan.tot_cur_bal,
            "total_bal_ex_mort": loan.total_bal_ex_mort,
            "total_bc_limit": loan.total_bc_limit,
            "percent_bc_gt_75": loan.percent_bc_gt_75,
            "open_acc": loan.open_acc,
            "total_acc": loan.total_acc,
            "mort_acc": loan.mort_acc,
            "pct_tl_nvr_dlq": loan.pct_tl_nvr_dlq,
            "inq_last_6mths": loan.inq_last_6mths,
            "acc_open_past_24mths": loan.acc_open_past_24mths,
            "credit_history_years": loan.credit_history_years,
            "loan_to_income": loan.loan_to_income,
            "installment_to_income": loan.installment_to_income,
            "revol_bal_to_income": loan.revol_bal_to_income,
            "total_bal_to_income": loan.total_bal_to_income,
        }

        df = pd.DataFrame([data])

        # --- Engineer features (same logic as notebook) ---

        df["has_previous_delinq"] = (
            df["mths_since_last_delinq"].notna().astype(int)
        )
        df["emp_length_missing"] = (
            df["emp_length_years"].isna().astype(int)
        )

        # --- Compute ratio features if missing ---

        if df["loan_to_income"].isna().all() and loan.annual_inc:
            df["loan_to_income"] = loan.loan_amnt / loan.annual_inc

        if df["installment_to_income"].isna().all() and loan.annual_inc:
            df["installment_to_income"] = (
                loan.installment / loan.annual_inc
            )

        if df["revol_bal_to_income"].isna().all() and loan.annual_inc:
            df["revol_bal_to_income"] = loan.revol_bal / loan.annual_inc

        if df["total_bal_to_income"].isna().all() and loan.annual_inc:
            tot_bal = loan.tot_cur_bal if loan.tot_cur_bal else 0
            df["total_bal_to_income"] = tot_bal / loan.annual_inc

        # Ensure exact feature order
        df = df[MODEL_FEATURES].copy()

        return df

    def predict_for_loan(self, loan: Loan) -> dict:
        """
        Run the XGBoost model on a Loan and return predictions.

        Returns:
            {
                "probability": 0.78,
                "probability_percent": 78.0,
                "predicted_class": 1,
                "prediction": "DEFAULT",
                "threshold": 0.45,
                "recommendation": "Human agent"
            }
        """
        self._load()

        df = self._loan_to_dataframe(loan)

        # Preprocess (same pipeline as training)
        X_processed = self._preprocessor.transform(df)

        # Predict
        probability = float(
            self._model.predict_proba(X_processed)[0, 1]
        )
        predicted_class = int(probability >= self._threshold)

        # Recommendation logic
        recommendation = "Human agent" if predicted_class == 1 else "AI agent"

        return {
            "probability": round(probability, 6),
            "probability_percent": round(probability * 100, 2),
            "predicted_class": predicted_class,
            "prediction": "DEFAULT" if predicted_class == 1 else "NON-DEFAULT",
            "threshold": self._threshold,
            "recommendation": recommendation,
        }
