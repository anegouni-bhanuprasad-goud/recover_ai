import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
from xgboost import XGBClassifier


BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"

XGB_MODEL_PATH = MODEL_DIR / "xgboost_final.json"
PREPROCESSOR_PATH = MODEL_DIR / "preprocessor_final.joblib"
THRESHOLD_PATH = MODEL_DIR / "threshold.json"
ENCODED_FEATURES_PATH = MODEL_DIR / "encoded_feature_names.json"
MODEL_FEATURES_PATH = MODEL_DIR / "model_features.json"

CATEGORICAL_COLUMNS = [
    "application_type",
    "home_ownership",
    "verification_status",
    "purpose",
]

_preprocessor = None
_model = None
_threshold = None
_encoded_feature_names: list[str] | None = None
_use_joblib_preprocessor = False


def _load_json(path: Path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _get_model_features() -> list[str]:
    if MODEL_FEATURES_PATH.exists():
        return _load_json(MODEL_FEATURES_PATH)
    return [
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


MODEL_FEATURES = _get_model_features()


def compute_engineered_features(data: dict) -> dict:
    """Fill ratio and flag features when the manager did not send them."""
    payload = dict(data)

    annual_inc = payload.get("annual_inc") or 0
    loan_amnt = payload.get("loan_amnt") or 0
    installment = payload.get("installment") or 0
    revol_bal = payload.get("revol_bal") or 0
    tot_cur_bal = payload.get("tot_cur_bal")
    if tot_cur_bal is None:
        tot_cur_bal = payload.get("total_bal_ex_mort") or 0

    if payload.get("loan_to_income") is None and annual_inc:
        payload["loan_to_income"] = float(loan_amnt) / float(annual_inc)

    if payload.get("installment_to_income") is None and annual_inc:
        payload["installment_to_income"] = float(installment) / float(annual_inc)

    if payload.get("revol_bal_to_income") is None and annual_inc:
        payload["revol_bal_to_income"] = float(revol_bal) / float(annual_inc)

    if payload.get("total_bal_to_income") is None and annual_inc:
        payload["total_bal_to_income"] = float(tot_cur_bal) / float(annual_inc)

    mths = payload.get("mths_since_last_delinq")
    payload["has_previous_delinq"] = int(
        mths is not None and not (isinstance(mths, float) and np.isnan(mths))
    )

    emp_length = payload.get("emp_length_years")
    payload["emp_length_missing"] = int(
        emp_length is None or (isinstance(emp_length, float) and np.isnan(emp_length))
    )

    return payload


def load_model():
    global _preprocessor, _model, _threshold, _encoded_feature_names
    global _use_joblib_preprocessor

    if _model is not None:
        return _preprocessor, _model, _threshold

    if not XGB_MODEL_PATH.exists():
        raise FileNotFoundError(f"XGBoost model not found: {XGB_MODEL_PATH}")

    if not THRESHOLD_PATH.exists():
        raise FileNotFoundError(f"Threshold file not found: {THRESHOLD_PATH}")

    if ENCODED_FEATURES_PATH.exists():
        _encoded_feature_names = _load_json(ENCODED_FEATURES_PATH)

    if PREPROCESSOR_PATH.exists():
        import joblib

        _preprocessor = joblib.load(PREPROCESSOR_PATH)
        _use_joblib_preprocessor = True

    model = XGBClassifier()
    model.load_model(XGB_MODEL_PATH)
    _model = model

    threshold_config = _load_json(THRESHOLD_PATH)
    _threshold = float(threshold_config["threshold"])

    return _preprocessor, _model, _threshold


def engineer_features(data: pd.DataFrame) -> pd.DataFrame:
    data = data.copy()
    data["has_previous_delinq"] = data["mths_since_last_delinq"].notna().astype(int)
    data["emp_length_missing"] = data["emp_length_years"].isna().astype(int)
    return data


def _to_feature_dict(payload) -> dict:
    if isinstance(payload, dict):
        return payload
    if hasattr(payload, "model_dump"):
        return payload.model_dump()
    if hasattr(payload, "__dict__") and not isinstance(payload, SimpleNamespace):
        return {
            key: value
            for key, value in vars(payload).items()
            if not key.startswith("_")
        }
    return vars(payload)


def create_input_dataframe(payload) -> pd.DataFrame:
    data = compute_engineered_features(_to_feature_dict(payload))
    df = pd.DataFrame([data])
    df = engineer_features(df)

    missing = [feature for feature in MODEL_FEATURES if feature not in df.columns]
    if missing:
        raise ValueError("Missing required features:\n" + "\n".join(missing))

    return df[MODEL_FEATURES].copy()


def _fallback_transform(df: pd.DataFrame) -> np.ndarray:
    """
    Reproduce ColumnTransformer-style num__/cat__ columns when
    preprocessor_final.joblib is not present.
    """
    if not _encoded_feature_names:
        raise FileNotFoundError(
            "Neither preprocessor_final.joblib nor encoded_feature_names.json "
            "is available for encoding."
        )

    cat_columns = sorted(CATEGORICAL_COLUMNS, key=len, reverse=True)
    row = []

    for name in _encoded_feature_names:
        if name.startswith("num__"):
            column = name[len("num__") :]
            value = df.iloc[0][column] if column in df.columns else np.nan
            row.append(0.0 if pd.isna(value) else float(value))
            continue

        if name.startswith("cat__"):
            remainder = name[len("cat__") :]
            matched_column = None
            for column in cat_columns:
                prefix = f"{column}_"
                if remainder.startswith(prefix):
                    matched_column = column
                    category = remainder[len(prefix) :]
                    break
            if matched_column is None:
                row.append(0.0)
                continue
            raw = df.iloc[0][matched_column] if matched_column in df.columns else None
            row.append(1.0 if str(raw) == category else 0.0)
            continue

        row.append(0.0)

    return np.array([row], dtype=float)


def _transform(df: pd.DataFrame):
    if _use_joblib_preprocessor and _preprocessor is not None:
        return _preprocessor.transform(df)
    return _fallback_transform(df)


def predict(payload) -> tuple[float, int, float]:
    load_model()
    df = create_input_dataframe(payload)
    processed = _transform(df)

    probability = float(_model.predict_proba(processed)[0, 1])
    predicted_class = int(probability >= _threshold)

    return probability, predicted_class, _threshold
