from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class LoanCreate(BaseModel):
    loan_code: str
    customer_id: int

    # Loan information
    loan_amnt: float
    term_months: int
    int_rate: float
    installment: float
    purpose: str
    application_type: str = "Individual"

    # Financial
    annual_inc: float
    dti: float | None = None
    emp_length_years: float | None = None

    # Housing / Verification
    home_ownership: str
    verification_status: str = "Not Verified"

    # Credit history
    pub_rec: float = 0
    pub_rec_bankruptcies: float | None = None
    tax_liens: float = 0
    acc_now_delinq: float = 0
    delinq_2yrs: float = 0
    delinq_amnt: float = 0
    mths_since_last_delinq: float | None = None
    collections_12_mths_ex_med: float = 0
    chargeoff_within_12_mths: float = 0
    num_accts_ever_120_pd: float | None = None
    num_tl_30dpd: float | None = None
    num_tl_90g_dpd_24m: float | None = None

    # Revolving credit
    revol_bal: float = 0
    revol_util: float | None = None
    bc_util: float | None = None
    avg_cur_bal: float | None = None
    tot_cur_bal: float | None = None
    total_bal_ex_mort: float | None = None
    total_bc_limit: float | None = None
    percent_bc_gt_75: float | None = None
    open_acc: float = 0
    total_acc: float = 0
    mort_acc: float | None = None
    pct_tl_nvr_dlq: float | None = None
    inq_last_6mths: float = 0
    acc_open_past_24mths: float | None = None
    credit_history_years: int = 0

    # Status
    status: str = "Current"
    issued_date: date | None = None
    due_date: date | None = None
    notes: str | None = None


class LoanUpdate(BaseModel):
    # All fields optional for partial updates
    loan_code: str | None = None
    loan_amnt: float | None = None
    term_months: int | None = None
    int_rate: float | None = None
    installment: float | None = None
    purpose: str | None = None
    application_type: str | None = None
    annual_inc: float | None = None
    dti: float | None = None
    emp_length_years: float | None = None
    home_ownership: str | None = None
    verification_status: str | None = None

    pub_rec: float | None = None
    pub_rec_bankruptcies: float | None = None
    tax_liens: float | None = None
    acc_now_delinq: float | None = None
    delinq_2yrs: float | None = None
    delinq_amnt: float | None = None
    mths_since_last_delinq: float | None = None
    collections_12_mths_ex_med: float | None = None
    chargeoff_within_12_mths: float | None = None
    num_accts_ever_120_pd: float | None = None
    num_tl_30dpd: float | None = None
    num_tl_90g_dpd_24m: float | None = None

    revol_bal: float | None = None
    revol_util: float | None = None
    bc_util: float | None = None
    avg_cur_bal: float | None = None
    tot_cur_bal: float | None = None
    total_bal_ex_mort: float | None = None
    total_bc_limit: float | None = None
    percent_bc_gt_75: float | None = None
    open_acc: float | None = None
    total_acc: float | None = None
    mort_acc: float | None = None
    pct_tl_nvr_dlq: float | None = None
    inq_last_6mths: float | None = None
    acc_open_past_24mths: float | None = None
    credit_history_years: int | None = None

    loan_to_income: float | None = None
    installment_to_income: float | None = None
    revol_bal_to_income: float | None = None
    total_bal_to_income: float | None = None

    status: str | None = None
    issued_date: date | None = None
    due_date: date | None = None
    notes: str | None = None


class LoanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    loan_code: str
    customer_id: int
    manager_id: int

    # Loan info
    loan_amnt: float
    term_months: int
    int_rate: float
    installment: float
    purpose: str
    application_type: str

    # Financial
    annual_inc: float
    dti: float | None
    emp_length_years: float | None

    # Housing
    home_ownership: str
    verification_status: str

    # Credit
    pub_rec: float
    pub_rec_bankruptcies: float | None
    tax_liens: float
    acc_now_delinq: float
    delinq_2yrs: float
    delinq_amnt: float
    mths_since_last_delinq: float | None
    collections_12_mths_ex_med: float
    chargeoff_within_12_mths: float
    num_accts_ever_120_pd: float | None
    num_tl_30dpd: float | None
    num_tl_90g_dpd_24m: float | None

    # Revolving
    revol_bal: float
    revol_util: float | None
    bc_util: float | None
    avg_cur_bal: float | None
    tot_cur_bal: float | None
    total_bal_ex_mort: float | None
    total_bc_limit: float | None
    percent_bc_gt_75: float | None
    open_acc: float
    total_acc: float
    mort_acc: float | None
    pct_tl_nvr_dlq: float | None
    inq_last_6mths: float
    acc_open_past_24mths: float | None
    credit_history_years: int

    # Engineered
    loan_to_income: float | None
    installment_to_income: float | None
    revol_bal_to_income: float | None
    total_bal_to_income: float | None
    has_previous_delinq: int | None
    emp_length_missing: int | None

    # ML
    loan_default_score: float | None
    recommendation: str | None

    # Status
    status: str
    issued_date: date | None
    due_date: date | None
    notes: str | None

    # Audit
    created_at: datetime
    updated_at: datetime
