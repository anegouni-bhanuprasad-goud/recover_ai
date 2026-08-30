import argparse
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from xgboost import XGBClassifier


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_DIR = BASE_DIR / "models"

XGB_MODEL_PATH = MODEL_DIR / "xgboost_final.json"
PREPROCESSOR_PATH = MODEL_DIR / "preprocessor_final.joblib"
THRESHOLD_PATH = MODEL_DIR / "threshold.json"
MODEL_FEATURES_PATH = MODEL_DIR / "model_features.json"


# ============================================================
# MODEL FEATURES
# ============================================================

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


# ============================================================
# LOAD MODEL
# ============================================================

def load_model():

    if not XGB_MODEL_PATH.exists():
        raise FileNotFoundError(
            f"XGBoost model not found:\n{XGB_MODEL_PATH}"
        )

    if not PREPROCESSOR_PATH.exists():
        raise FileNotFoundError(
            f"Preprocessor not found:\n{PREPROCESSOR_PATH}"
        )

    if not THRESHOLD_PATH.exists():
        raise FileNotFoundError(
            f"Threshold file not found:\n{THRESHOLD_PATH}"
        )

    print("Loading preprocessor...")

    preprocessor = joblib.load(
        PREPROCESSOR_PATH
    )

    print("Loading XGBoost model...")

    model = XGBClassifier()

    model.load_model(
        XGB_MODEL_PATH
    )

    print("Loading threshold...")

    with open(THRESHOLD_PATH, "r") as f:
        threshold_config = json.load(f)

    threshold = float(
        threshold_config["threshold"]
    )

    print("Model loaded successfully.")

    return (
        preprocessor,
        model,
        threshold
    )


# ============================================================
# FEATURE ENGINEERING
# ============================================================

def engineer_features(data):

    # Same logic as notebook
    data["has_previous_delinq"] = (
        data["mths_since_last_delinq"]
        .notna()
        .astype(int)
    )

    # Same logic as notebook
    data["emp_length_missing"] = (
        data["emp_length_years"]
        .isna()
        .astype(int)
    )

    return data


# ============================================================
# CREATE INPUT DATAFRAME
# ============================================================

def create_input_dataframe(args):

    data = vars(args).copy()

    df = pd.DataFrame(
        [data]
    )

    # Reproduce notebook feature engineering
    df = engineer_features(df)

    # Verify required features
    missing = [
        feature
        for feature in MODEL_FEATURES
        if feature not in df.columns
    ]

    if missing:

        raise ValueError(
            "Missing required features:\n"
            + "\n".join(missing)
        )

    # Exact feature ordering
    df = df[
        MODEL_FEATURES
    ].copy()

    return df


# ============================================================
# CLI ARGUMENTS
# ============================================================

def parse_arguments():

    parser = argparse.ArgumentParser(
        description="BFSI XGBoost Loan Default Prediction"
    )

    parser.add_argument("--loan_amnt", type=float, required=True)
    parser.add_argument("--term_months", type=float, required=True)
    parser.add_argument("--int_rate", type=float, required=True)
    parser.add_argument("--installment", type=float, required=True)

    parser.add_argument("--purpose", type=str, required=True)
    parser.add_argument("--application_type", type=str, required=True)

    parser.add_argument("--annual_inc", type=float, required=True)
    parser.add_argument("--dti", type=float, required=True)
    parser.add_argument("--emp_length_years", type=float, required=True)

    parser.add_argument("--home_ownership", type=str, required=True)
    parser.add_argument("--verification_status", type=str, required=True)

    parser.add_argument("--pub_rec", type=float, required=True)
    parser.add_argument(
        "--pub_rec_bankruptcies",
        type=float,
        required=True
    )

    parser.add_argument("--tax_liens", type=float, required=True)
    parser.add_argument("--acc_now_delinq", type=float, required=True)
    parser.add_argument("--delinq_2yrs", type=float, required=True)
    parser.add_argument("--delinq_amnt", type=float, required=True)

    parser.add_argument(
        "--mths_since_last_delinq",
        type=float,
        required=True
    )

    parser.add_argument(
        "--collections_12_mths_ex_med",
        type=float,
        required=True
    )

    parser.add_argument(
        "--chargeoff_within_12_mths",
        type=float,
        required=True
    )

    parser.add_argument(
        "--num_accts_ever_120_pd",
        type=float,
        required=True
    )

    parser.add_argument(
        "--num_tl_30dpd",
        type=float,
        required=True
    )

    parser.add_argument(
        "--num_tl_90g_dpd_24m",
        type=float,
        required=True
    )

    parser.add_argument("--revol_bal", type=float, required=True)
    parser.add_argument("--revol_util", type=float, required=True)
    parser.add_argument("--bc_util", type=float, required=True)

    parser.add_argument("--avg_cur_bal", type=float, required=True)
    parser.add_argument("--tot_cur_bal", type=float, required=True)

    parser.add_argument(
        "--total_bal_ex_mort",
        type=float,
        required=True
    )

    parser.add_argument(
        "--total_bc_limit",
        type=float,
        required=True
    )

    parser.add_argument(
        "--percent_bc_gt_75",
        type=float,
        required=True
    )

    parser.add_argument("--open_acc", type=float, required=True)
    parser.add_argument("--total_acc", type=float, required=True)
    parser.add_argument("--mort_acc", type=float, required=True)

    parser.add_argument(
        "--pct_tl_nvr_dlq",
        type=float,
        required=True
    )

    parser.add_argument(
        "--inq_last_6mths",
        type=float,
        required=True
    )

    parser.add_argument(
        "--acc_open_past_24mths",
        type=float,
        required=True
    )

    parser.add_argument(
        "--credit_history_years",
        type=float,
        required=True
    )

    parser.add_argument(
        "--loan_to_income",
        type=float,
        required=True
    )

    parser.add_argument(
        "--installment_to_income",
        type=float,
        required=True
    )

    parser.add_argument(
        "--revol_bal_to_income",
        type=float,
        required=True
    )

    parser.add_argument(
        "--total_bal_to_income",
        type=float,
        required=True
    )

    return parser.parse_args()


# ============================================================
# PREDICTION
# ============================================================

def predict(args):

    preprocessor, model, threshold = load_model()

    # Raw input
    df = create_input_dataframe(args)

    # IMPORTANT:
    # The XGBoost model was trained on encoded data.
    # Therefore preprocessing must happen before XGBoost.
    X_processed = preprocessor.transform(df)

    probability = float(
        model.predict_proba(
            X_processed
        )[0, 1]
    )

    predicted_class = int(
        probability >= threshold
    )

    return (
        probability,
        predicted_class,
        threshold
    )


# ============================================================
# MAIN
# ============================================================

def main():

    args = parse_arguments()

    try:

        probability, predicted_class, threshold = predict(
            args
        )

        print("\n" + "=" * 55)
        print("          BFSI DEFAULT PREDICTION")
        print("=" * 55)

        print(
            f"Predicted Probability : "
            f"{probability:.6f}"
        )

        print(
            f"Predicted Probability : "
            f"{probability * 100:.2f}%"
        )

        print(
            f"Decision Threshold    : "
            f"{threshold:.2f}"
        )

        print(
            f"Predicted Class       : "
            f"{predicted_class}"
        )

        if predicted_class == 1:

            print(
                "Prediction             : DEFAULT"
            )

        else:

            print(
                "Prediction             : NON-DEFAULT"
            )

        print("=" * 55)

    except Exception as e:

        print("\nERROR:")
        print(str(e))

        sys.exit(1)


if __name__ == "__main__":
    main()