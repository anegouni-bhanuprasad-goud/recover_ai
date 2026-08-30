from datetime import date

from app.database import Base, SessionLocal, engine
from app.models.employee import Employee, UserRole
from app.models.customer import Customer
from app.models.loan import Loan, LoanRecommendation
from app.services.auth_service import hash_password


def seed_employees(db):
    employees = [
        {
            "employee_code": "ADM001",
            "first_name": "System",
            "last_name": "Administrator",
            "email": "admin@bfsi.com",
            "phone": "9000000001",
            "password": "Admin@123",
            "role": UserRole.ADMIN,
        },
        {
            "employee_code": "MGR001",
            "first_name": "Rahul",
            "last_name": "Sharma",
            "email": "manager@bfsi.com",
            "phone": "9000000002",
            "password": "Manager@123",
            "role": UserRole.MANAGER,
        },
        {
            "employee_code": "AGT001",
            "first_name": "Arjun",
            "last_name": "Kumar",
            "email": "agent@bfsi.com",
            "phone": "9000000003",
            "password": "Agent@123",
            "role": UserRole.RECOVERY_AGENT,
        },
    ]

    for employee_data in employees:
        existing_employee = (
            db.query(Employee)
            .filter(
                Employee.email == employee_data["email"]
            )
            .first()
        )

        if existing_employee:
            print(
                f"Skipping employee "
                f"{employee_data['email']} - already exists"
            )
            continue

        employee = Employee(
            employee_code=employee_data["employee_code"],
            first_name=employee_data["first_name"],
            last_name=employee_data["last_name"],
            email=employee_data["email"],
            phone=employee_data["phone"],
            password_hash=hash_password(
                employee_data["password"]
            ),
            role=employee_data["role"],
            is_active=True,
        )

        db.add(employee)

    db.commit()

    print("Employee seeding completed.")


def seed_customers(db):
    manager = (
        db.query(Employee)
        .filter(Employee.email == "manager@bfsi.com")
        .first()
    )

    if not manager:
        print("Manager not found. Cannot seed customers.")
        return

    customers = [
        {
            "customer_code": "CUS001",
            "first_name": "Amit",
            "last_name": "Verma",
            "phone": "9100000001",
            "email": "amit.verma@gmail.com",
            "date_of_birth": date(1988, 5, 14),
        },
        {
            "customer_code": "CUS002",
            "first_name": "Priya",
            "last_name": "Mehta",
            "phone": "9100000002",
            "email": "priya.mehta@gmail.com",
            "date_of_birth": date(1992, 8, 21),
        },
        {
            "customer_code": "CUS003",
            "first_name": "Rakesh",
            "last_name": "Patel",
            "phone": "9100000003",
            "email": "rakesh.patel@gmail.com",
            "date_of_birth": date(1985, 2, 10),
        },
        {
            "customer_code": "CUS004",
            "first_name": "Sneha",
            "last_name": "Iyer",
            "phone": "9100000004",
            "email": "sneha.iyer@gmail.com",
            "date_of_birth": date(1990, 11, 5),
        },
        {
            "customer_code": "CUS005",
            "first_name": "Vikram",
            "last_name": "Singh",
            "phone": "9100000005",
            "email": "vikram.singh@gmail.com",
            "date_of_birth": date(1982, 7, 19),
        },
    ]

    for customer_data in customers:
        existing_customer = (
            db.query(Customer)
            .filter(
                Customer.customer_code
                == customer_data["customer_code"]
            )
            .first()
        )

        if existing_customer:
            print(
                f"Skipping customer "
                f"{customer_data['customer_code']} - already exists"
            )
            continue

        customer = Customer(
            customer_code=customer_data["customer_code"],
            first_name=customer_data["first_name"],
            last_name=customer_data["last_name"],
            phone=customer_data["phone"],
            email=customer_data["email"],
            date_of_birth=customer_data["date_of_birth"],
            manager_id=manager.id,
        )

        db.add(customer)

    db.commit()

    print("Customer seeding completed.")


def seed_loans(db):
    manager = (
        db.query(Employee)
        .filter(Employee.email == "manager@bfsi.com")
        .first()
    )

    if not manager:
        print("Manager not found. Cannot seed loans.")
        return

    customers = (
        db.query(Customer)
        .filter(Customer.manager_id == manager.id)
        .order_by(Customer.id)
        .all()
    )

    if len(customers) < 5:
        print("Not enough customers found. Cannot seed loans.")
        return

    loans = [
        {
            "loan_code": "LN001",
            "customer_id": customers[0].id,

            "loan_amnt": 15000.0,
            "term_months": 36,
            "int_rate": 12.5,
            "installment": 502.10,
            "purpose": "debt_consolidation",
            "application_type": "Individual",

            "annual_inc": 75000.0,
            "dti": 18.5,
            "emp_length_years": 5.0,

            "home_ownership": "RENT",
            "verification_status": "Verified",

            "pub_rec": 0.0,
            "pub_rec_bankruptcies": 0.0,
            "tax_liens": 0.0,
            "acc_now_delinq": 0.0,
            "delinq_2yrs": 0.0,
            "delinq_amnt": 0.0,
            "mths_since_last_delinq": 24.0,
            "collections_12_mths_ex_med": 0.0,
            "chargeoff_within_12_mths": 0.0,
            "num_accts_ever_120_pd": 0.0,
            "num_tl_30dpd": 0.0,
            "num_tl_90g_dpd_24m": 0.0,

            "revol_bal": 10000.0,
            "revol_util": 45.0,
            "bc_util": 40.0,
            "avg_cur_bal": 5000.0,
            "tot_cur_bal": 50000.0,
            "total_bal_ex_mort": 30000.0,
            "total_bc_limit": 25000.0,
            "percent_bc_gt_75": 20.0,

            "open_acc": 8.0,
            "total_acc": 20.0,
            "mort_acc": 1.0,
            "pct_tl_nvr_dlq": 95.0,
            "inq_last_6mths": 1.0,
            "acc_open_past_24mths": 2.0,
            "credit_history_years": 10,

            "loan_to_income": 0.20,
            "installment_to_income": 0.08,
            "revol_bal_to_income": 0.13,
            "total_bal_to_income": 0.67,

            "has_previous_delinq": 0,
            "emp_length_missing": 0,

            "loan_default_score": 0.18,
            "recommendation": LoanRecommendation.HUMAN_AGENT,

            "status": "ACTIVE",
            "issued_date": date(2025, 1, 15),
            "due_date": date(2028, 1, 15),
            "notes": "Regular repayment history.",
        },

        {
            "loan_code": "LN002",
            "customer_id": customers[1].id,

            "loan_amnt": 25000.0,
            "term_months": 60,
            "int_rate": 15.2,
            "installment": 595.25,
            "purpose": "home_improvement",
            "application_type": "Individual",

            "annual_inc": 62000.0,
            "dti": 28.4,
            "emp_length_years": 3.0,

            "home_ownership": "MORTGAGE",
            "verification_status": "Source Verified",

            "pub_rec": 0.0,
            "pub_rec_bankruptcies": 0.0,
            "tax_liens": 0.0,
            "acc_now_delinq": 0.0,
            "delinq_2yrs": 1.0,
            "delinq_amnt": 250.0,
            "mths_since_last_delinq": 18.0,
            "collections_12_mths_ex_med": 0.0,
            "chargeoff_within_12_mths": 0.0,
            "num_accts_ever_120_pd": 1.0,
            "num_tl_30dpd": 0.0,
            "num_tl_90g_dpd_24m": 1.0,

            "revol_bal": 18000.0,
            "revol_util": 62.0,
            "bc_util": 58.0,
            "avg_cur_bal": 7200.0,
            "tot_cur_bal": 72000.0,
            "total_bal_ex_mort": 42000.0,
            "total_bc_limit": 30000.0,
            "percent_bc_gt_75": 35.0,

            "open_acc": 10.0,
            "total_acc": 25.0,
            "mort_acc": 2.0,
            "pct_tl_nvr_dlq": 88.0,
            "inq_last_6mths": 2.0,
            "acc_open_past_24mths": 4.0,
            "credit_history_years": 12,

            "loan_to_income": 0.40,
            "installment_to_income": 0.115,
            "revol_bal_to_income": 0.29,
            "total_bal_to_income": 1.16,

            "has_previous_delinq": 1,
            "emp_length_missing": 0,

            "loan_default_score": 0.62,
            "recommendation": LoanRecommendation.AI_AGENT,

            "status": "ACTIVE",
            "issued_date": date(2024, 8, 10),
            "due_date": date(2029, 8, 10),
            "notes": "Previous delinquency detected.",
        },

        {
            "loan_code": "LN003",
            "customer_id": customers[2].id,

            "loan_amnt": 10000.0,
            "term_months": 36,
            "int_rate": 10.8,
            "installment": 326.50,
            "purpose": "credit_card",
            "application_type": "Individual",

            "annual_inc": 90000.0,
            "dti": 15.2,
            "emp_length_years": 8.0,

            "home_ownership": "OWN",
            "verification_status": "Verified",

            "pub_rec": 0.0,
            "pub_rec_bankruptcies": 0.0,
            "tax_liens": 0.0,
            "acc_now_delinq": 0.0,
            "delinq_2yrs": 0.0,
            "delinq_amnt": 0.0,
            "mths_since_last_delinq": None,
            "collections_12_mths_ex_med": 0.0,
            "chargeoff_within_12_mths": 0.0,
            "num_accts_ever_120_pd": 0.0,
            "num_tl_30dpd": 0.0,
            "num_tl_90g_dpd_24m": 0.0,

            "revol_bal": 5000.0,
            "revol_util": 25.0,
            "bc_util": 22.0,
            "avg_cur_bal": 3500.0,
            "tot_cur_bal": 35000.0,
            "total_bal_ex_mort": 22000.0,
            "total_bc_limit": 22000.0,
            "percent_bc_gt_75": 5.0,

            "open_acc": 6.0,
            "total_acc": 18.0,
            "mort_acc": 1.0,
            "pct_tl_nvr_dlq": 100.0,
            "inq_last_6mths": 0.0,
            "acc_open_past_24mths": 1.0,
            "credit_history_years": 15,

            "loan_to_income": 0.111,
            "installment_to_income": 0.0435,
            "revol_bal_to_income": 0.056,
            "total_bal_to_income": 0.389,

            "has_previous_delinq": 0,
            "emp_length_missing": 0,

            "loan_default_score": 0.08,
            "recommendation": LoanRecommendation.HUMAN_AGENT,

            "status": "CLOSED",
            "issued_date": date(2021, 3, 20),
            "due_date": date(2024, 3, 20),
            "notes": "Loan successfully recovered.",
        },

        {
            "loan_code": "LN004",
            "customer_id": customers[3].id,

            "loan_amnt": 30000.0,
            "term_months": 60,
            "int_rate": 18.5,
            "installment": 767.40,
            "purpose": "small_business",
            "application_type": "Individual",

            "annual_inc": 50000.0,
            "dti": 35.6,
            "emp_length_years": 2.0,

            "home_ownership": "RENT",
            "verification_status": "Not Verified",

            "pub_rec": 1.0,
            "pub_rec_bankruptcies": 1.0,
            "tax_liens": 0.0,
            "acc_now_delinq": 1.0,
            "delinq_2yrs": 3.0,
            "delinq_amnt": 1500.0,
            "mths_since_last_delinq": 5.0,
            "collections_12_mths_ex_med": 1.0,
            "chargeoff_within_12_mths": 1.0,
            "num_accts_ever_120_pd": 3.0,
            "num_tl_30dpd": 1.0,
            "num_tl_90g_dpd_24m": 2.0,

            "revol_bal": 24000.0,
            "revol_util": 82.0,
            "bc_util": 86.0,
            "avg_cur_bal": 4000.0,
            "tot_cur_bal": 40000.0,
            "total_bal_ex_mort": 36000.0,
            "total_bc_limit": 28000.0,
            "percent_bc_gt_75": 70.0,

            "open_acc": 12.0,
            "total_acc": 19.0,
            "mort_acc": 0.0,
            "pct_tl_nvr_dlq": 72.0,
            "inq_last_6mths": 5.0,
            "acc_open_past_24mths": 6.0,
            "credit_history_years": 7,

            "loan_to_income": 0.60,
            "installment_to_income": 0.184,
            "revol_bal_to_income": 0.48,
            "total_bal_to_income": 0.80,

            "has_previous_delinq": 1,
            "emp_length_missing": 0,

            "loan_default_score": 0.88,
            "recommendation": LoanRecommendation.HUMAN_AGENT,

            "status": "ACTIVE",
            "issued_date": date(2024, 5, 5),
            "due_date": date(2029, 5, 5),
            "notes": "High-risk account requiring recovery intervention.",
        },

        {
            "loan_code": "LN005",
            "customer_id": customers[4].id,

            "loan_amnt": 20000.0,
            "term_months": 48,
            "int_rate": 13.7,
            "installment": 540.30,
            "purpose": "major_purchase",
            "application_type": "Individual",

            "annual_inc": 68000.0,
            "dti": 22.7,
            "emp_length_years": 6.0,

            "home_ownership": "MORTGAGE",
            "verification_status": "Verified",

            "pub_rec": 0.0,
            "pub_rec_bankruptcies": 0.0,
            "tax_liens": 0.0,
            "acc_now_delinq": 0.0,
            "delinq_2yrs": 1.0,
            "delinq_amnt": 100.0,
            "mths_since_last_delinq": 30.0,
            "collections_12_mths_ex_med": 0.0,
            "chargeoff_within_12_mths": 0.0,
            "num_accts_ever_120_pd": 1.0,
            "num_tl_30dpd": 0.0,
            "num_tl_90g_dpd_24m": 0.0,

            "revol_bal": 12000.0,
            "revol_util": 50.0,
            "bc_util": 48.0,
            "avg_cur_bal": 6000.0,
            "tot_cur_bal": 60000.0,
            "total_bal_ex_mort": 35000.0,
            "total_bc_limit": 24000.0,
            "percent_bc_gt_75": 25.0,

            "open_acc": 9.0,
            "total_acc": 22.0,
            "mort_acc": 2.0,
            "pct_tl_nvr_dlq": 93.0,
            "inq_last_6mths": 2.0,
            "acc_open_past_24mths": 3.0,
            "credit_history_years": 11,

            "loan_to_income": 0.294,
            "installment_to_income": 0.095,
            "revol_bal_to_income": 0.176,
            "total_bal_to_income": 0.515,

            "has_previous_delinq": 1,
            "emp_length_missing": 0,

            "loan_default_score": 0.55,
            "recommendation": LoanRecommendation.AI_AGENT,

            "status": "ACTIVE",
            "issued_date": date(2025, 2, 1),
            "due_date": date(2029, 2, 1),
            "notes": "Moderate recovery risk.",
        },
    ]

    for loan_data in loans:
        existing_loan = (
            db.query(Loan)
            .filter(
                Loan.loan_code == loan_data["loan_code"]
            )
            .first()
        )

        if existing_loan:
            print(
                f"Skipping loan "
                f"{loan_data['loan_code']} - already exists"
            )
            continue

        loan = Loan(
            loan_code=loan_data["loan_code"],
            customer_id=loan_data["customer_id"],
            manager_id=manager.id,

            loan_amnt=loan_data["loan_amnt"],
            term_months=loan_data["term_months"],
            int_rate=loan_data["int_rate"],
            installment=loan_data["installment"],
            purpose=loan_data["purpose"],
            application_type=loan_data["application_type"],

            annual_inc=loan_data["annual_inc"],
            dti=loan_data["dti"],
            emp_length_years=loan_data["emp_length_years"],

            home_ownership=loan_data["home_ownership"],
            verification_status=loan_data["verification_status"],

            pub_rec=loan_data["pub_rec"],
            pub_rec_bankruptcies=loan_data["pub_rec_bankruptcies"],
            tax_liens=loan_data["tax_liens"],
            acc_now_delinq=loan_data["acc_now_delinq"],
            delinq_2yrs=loan_data["delinq_2yrs"],
            delinq_amnt=loan_data["delinq_amnt"],
            mths_since_last_delinq=loan_data[
                "mths_since_last_delinq"
            ],
            collections_12_mths_ex_med=loan_data[
                "collections_12_mths_ex_med"
            ],
            chargeoff_within_12_mths=loan_data[
                "chargeoff_within_12_mths"
            ],
            num_accts_ever_120_pd=loan_data[
                "num_accts_ever_120_pd"
            ],
            num_tl_30dpd=loan_data["num_tl_30dpd"],
            num_tl_90g_dpd_24m=loan_data[
                "num_tl_90g_dpd_24m"
            ],

            revol_bal=loan_data["revol_bal"],
            revol_util=loan_data["revol_util"],
            bc_util=loan_data["bc_util"],
            avg_cur_bal=loan_data["avg_cur_bal"],
            tot_cur_bal=loan_data["tot_cur_bal"],
            total_bal_ex_mort=loan_data["total_bal_ex_mort"],
            total_bc_limit=loan_data["total_bc_limit"],
            percent_bc_gt_75=loan_data["percent_bc_gt_75"],

            open_acc=loan_data["open_acc"],
            total_acc=loan_data["total_acc"],
            mort_acc=loan_data["mort_acc"],
            pct_tl_nvr_dlq=loan_data["pct_tl_nvr_dlq"],
            inq_last_6mths=loan_data["inq_last_6mths"],
            acc_open_past_24mths=loan_data[
                "acc_open_past_24mths"
            ],
            credit_history_years=loan_data[
                "credit_history_years"
            ],

            loan_to_income=loan_data["loan_to_income"],
            installment_to_income=loan_data[
                "installment_to_income"
            ],
            revol_bal_to_income=loan_data[
                "revol_bal_to_income"
            ],
            total_bal_to_income=loan_data[
                "total_bal_to_income"
            ],
            has_previous_delinq=loan_data[
                "has_previous_delinq"
            ],
            emp_length_missing=loan_data[
                "emp_length_missing"
            ],

            loan_default_score=loan_data[
                "loan_default_score"
            ],
            recommendation=loan_data[
                "recommendation"
            ],

            status=loan_data["status"],
            issued_date=loan_data["issued_date"],
            due_date=loan_data["due_date"],
            notes=loan_data["notes"],
        )

        db.add(loan)

    db.commit()

    print("Loan seeding completed.")


def seed_database():
    # Create all tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        seed_employees(db)
        seed_customers(db)
        seed_loans(db)

        print("\nDatabase seeding completed successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()