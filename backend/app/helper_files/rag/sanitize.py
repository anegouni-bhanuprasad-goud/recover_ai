"""PII sanitization before LLM calls."""

import logging
from typing import Tuple

logger = logging.getLogger(__name__)

PII_FIELDS = {
    "customer_name", "name", "full_name", "first_name", "last_name",
    "borrower_name", "co_borrower_name", "guarantor_name",
    "phone", "phone_number", "mobile", "contact", "contact_number",
    "email", "email_address", "email_id",
    "ssn", "social_security", "aadhaar", "aadhaar_number",
    "pan", "pan_number", "passport", "passport_number",
    "voter_id", "driving_license",
    "address", "full_address", "street", "street_address",
    "city", "zip", "zipcode", "zip_code", "postal_code",
    "address_line_1", "address_line_2",
    "account_number", "account_no", "loan_id", "customer_id",
    "member_id", "application_id", "reference_number", "loan_code",
    "dob", "date_of_birth", "birth_date", "age",
    "bank_account", "ifsc", "bank_name", "branch",
    "card_number", "cvv", "expiry",
    "manager_id", "id",
}

SAFE_FIELDS = {
    "loan_amnt", "funded_amnt", "term", "term_months", "int_rate", "installment",
    "purpose", "application_type", "grade", "sub_grade",
    "annual_inc", "emp_length", "emp_length_years", "home_ownership",
    "verification_status", "addr_state", "dti", "earliest_cr_line",
    "pub_rec", "pub_rec_bankruptcies", "tax_liens",
    "acc_now_delinq", "delinq_2yrs", "delinq_amnt",
    "mths_since_last_delinq", "collections_12_mths_ex_med",
    "chargeoff_within_12_mths", "num_accts_ever_120_pd",
    "num_tl_30dpd", "num_tl_90g_dpd_24m",
    "revol_bal", "revol_util", "bc_util",
    "avg_cur_bal", "tot_cur_bal", "total_bal_ex_mort",
    "total_bc_limit", "percent_bc_gt_75",
    "open_acc", "total_acc", "mort_acc",
    "pct_tl_nvr_dlq", "inq_last_6mths", "acc_open_past_24mths",
    "credit_history_years",
    "loan_to_income", "installment_to_income",
    "revol_bal_to_income", "total_bal_to_income",
    "has_previous_delinq", "emp_length_missing",
    "loan_status", "status", "recoveries", "collection_recovery_fee",
    "loan_default_score", "predicted_default_class",
}


def sanitize_customer_data(customer: dict) -> Tuple[dict, list[str]]:
    sanitized = {}
    removed_fields = []

    for key, value in customer.items():
        key_lower = key.lower().strip()

        if key_lower in PII_FIELDS:
            removed_fields.append(key)
        elif key_lower in SAFE_FIELDS:
            sanitized[key] = value
        else:
            sanitized[key] = value
            logger.debug("Unknown field passed through: %s", key)

    if removed_fields:
        logger.warning("Removed PII fields before LLM call: %s", removed_fields)

    return sanitized, removed_fields
