from datetime import date, datetime
from enum import Enum

from sqlalchemy import (
    Date,
    DateTime,
    Enum as SQLEnum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class LoanRecommendation(str, Enum):
    AI_AGENT = "AI agent"
    HUMAN_AGENT = "Human agent"


class Loan(Base):
    __tablename__ = "loan"

    # ---------------------------------------------
    # Primary Key
    # ---------------------------------------------

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    loan_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )

    # ---------------------------------------------
    # Foreign Keys
    # ---------------------------------------------

    customer_id: Mapped[int] = mapped_column(
        ForeignKey(
            "customer.id",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    manager_id: Mapped[int] = mapped_column(
        ForeignKey(
            "employees.id",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    # ---------------------------------------------
    # Loan Information
    # ---------------------------------------------

    loan_amnt: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    term_months: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    int_rate: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    installment: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    purpose: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    application_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # ---------------------------------------------
    # Financial Information
    # ---------------------------------------------

    annual_inc: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    dti: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    emp_length_years: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    # ---------------------------------------------
    # Housing / Verification
    # ---------------------------------------------

    home_ownership: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    verification_status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # ---------------------------------------------
    # Credit History
    # ---------------------------------------------

    pub_rec: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    pub_rec_bankruptcies: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    tax_liens: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    acc_now_delinq: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    delinq_2yrs: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    delinq_amnt: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    mths_since_last_delinq: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    collections_12_mths_ex_med: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    chargeoff_within_12_mths: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    num_accts_ever_120_pd: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    num_tl_30dpd: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    num_tl_90g_dpd_24m: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    # ---------------------------------------------
    # Revolving Credit
    # ---------------------------------------------

    revol_bal: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    revol_util: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    bc_util: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    avg_cur_bal: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    tot_cur_bal: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    total_bal_ex_mort: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    total_bc_limit: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    percent_bc_gt_75: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    open_acc: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    total_acc: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    mort_acc: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    pct_tl_nvr_dlq: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    inq_last_6mths: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0,
    )

    acc_open_past_24mths: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    credit_history_years: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # ---------------------------------------------
    # Engineered Features
    # ---------------------------------------------

    loan_to_income: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    installment_to_income: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    revol_bal_to_income: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    total_bal_to_income: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    has_previous_delinq: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    emp_length_missing: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    # ---------------------------------------------
    # ML Prediction
    # ---------------------------------------------

    loan_default_score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    recommendation: Mapped[LoanRecommendation | None] = mapped_column(
        SQLEnum(LoanRecommendation),
        nullable=True,
        index=True,
    )

    # ---------------------------------------------
    # Loan Status
    # ---------------------------------------------

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="ACTIVE",
        index=True,
    )

    issued_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    due_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # ---------------------------------------------
    # Audit
    # ---------------------------------------------

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # ---------------------------------------------
    # Relationships
    # ---------------------------------------------

    customer = relationship(
        "Customer",
        back_populates="loans",
    )

    manager = relationship(
        "Employee",
        foreign_keys=[manager_id],
        back_populates="loans",
    )