"""
Service layer for RAG-based loan recovery recommendations.

Converts a Loan DB record into the Lending-Club-compatible dict the
RAG engine expects, calls the engine, parses the response and returns
a structured result ready for the API.
"""

import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.models.loan import Loan
from app.rag import (
    aget_recommendation,
    format_for_api,
    get_recommendation,
    get_store_info,
    ingest_all_policies,
    ingest_policy,
    parse_recommendation,
    replace_policy,
)
from app.rag.mapper import ColumnMapper

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------
# Column mapping: Loan model → Lending Club field names
# ---------------------------------------------------------------

# Custom mapping for fields where the DB column name differs
# from the Lending Club dataset column name.
_DB_TO_LC_MAPPING = {
    "term_months": "term",
    "emp_length_years": "emp_length",
    "status": "loan_status",
}

_mapper = ColumnMapper(custom_mapping=_DB_TO_LC_MAPPING)


def _loan_to_rag_dict(loan: Loan) -> dict:
    """
    Convert a Loan ORM object into the dict format the RAG engine expects.

    Handles:
    - Mapping DB column names → Lending Club names
    - Formatting term_months (int) → "36 months" (str)
    - Formatting emp_length_years (float) → "10+ years" (str)
    - Injecting customer PII fields (which the sanitizer will strip)
    """
    raw = {
        # Loan info
        "loan_amnt": loan.loan_amnt,
        "funded_amnt": loan.loan_amnt,  # Same as loan_amnt in our schema
        "term_months": loan.term_months,
        "int_rate": loan.int_rate,
        "installment": loan.installment,
        "purpose": loan.purpose,
        "application_type": loan.application_type,

        # Financial
        "annual_inc": loan.annual_inc,
        "dti": loan.dti,
        "emp_length_years": loan.emp_length_years,

        # Housing
        "home_ownership": loan.home_ownership,
        "verification_status": loan.verification_status,

        # Delinquency
        "status": loan.status,
        "acc_now_delinq": loan.acc_now_delinq,
        "delinq_2yrs": loan.delinq_2yrs,
        "delinq_amnt": loan.delinq_amnt,
        "mths_since_last_delinq": loan.mths_since_last_delinq,
        "num_tl_30dpd": loan.num_tl_30dpd,
        "num_tl_90g_dpd_24m": loan.num_tl_90g_dpd_24m,
        "num_accts_ever_120_pd": loan.num_accts_ever_120_pd,
        "collections_12_mths_ex_med": loan.collections_12_mths_ex_med,
        "chargeoff_within_12_mths": loan.chargeoff_within_12_mths,

        # Credit
        "pub_rec": loan.pub_rec,
        "pub_rec_bankruptcies": loan.pub_rec_bankruptcies,
        "tax_liens": loan.tax_liens,

        # Revolving
        "revol_bal": loan.revol_bal,
        "revol_util": loan.revol_util,
        "bc_util": loan.bc_util,
        "open_acc": loan.open_acc,
        "total_acc": loan.total_acc,
        "mort_acc": loan.mort_acc,
        "pct_tl_nvr_dlq": loan.pct_tl_nvr_dlq,
        "inq_last_6mths": loan.inq_last_6mths,
        "acc_open_past_24mths": loan.acc_open_past_24mths,

        # Recovery
        "recoveries": 0.0,
        "collection_recovery_fee": 0.0,
    }

    # --- Format term: 36 → "36 months" ---
    if loan.term_months is not None:
        raw["term_months"] = f"{loan.term_months} months"

    # --- Format emp_length: 10.0 → "10+ years", 3.0 → "3 years" ---
    if loan.emp_length_years is not None:
        years = loan.emp_length_years
        if years >= 10:
            raw["emp_length_years"] = "10+ years"
        elif years < 1:
            raw["emp_length_years"] = "< 1 year"
        else:
            raw["emp_length_years"] = f"{int(years)} years"

    # --- Inject customer PII (sanitizer will strip these) ---
    if loan.customer:
        customer = loan.customer
        name_parts = [customer.first_name or ""]
        if customer.last_name:
            name_parts.append(customer.last_name)
        raw["customer_name"] = " ".join(name_parts).strip()

        if customer.phone:
            raw["phone_number"] = customer.phone
        if customer.email:
            raw["email"] = customer.email

    # Map DB column names → Lending Club names
    mapped = _mapper.map(raw)

    return mapped


# ---------------------------------------------------------------
# Public API
# ---------------------------------------------------------------


async def get_loan_recommendation(loan: Loan) -> dict:
    """
    Get a RAG-based recovery recommendation for a loan.

    Returns the structured format from format_for_api() which includes:
    - sections (summary, strategy, risk_level, etc.)
    - labels (risk, bucket)
    - full_recommendation (raw markdown)
    - sources (retrieved policy excerpts)
    - metadata (cached, pii_removed)
    """
    customer_dict = _loan_to_rag_dict(loan)

    # Use the async version for FastAPI
    result = await aget_recommendation(customer_dict)

    # Parse into structured sections
    parsed = parse_recommendation(result["recommendation"])

    # Format for API consumption
    api_response = format_for_api(result, parsed)

    return api_response


def get_loan_recommendation_sync(loan: Loan) -> dict:
    """Synchronous version of get_loan_recommendation."""
    customer_dict = _loan_to_rag_dict(loan)
    result = get_recommendation(customer_dict)
    parsed = parse_recommendation(result["recommendation"])
    return format_for_api(result, parsed)
