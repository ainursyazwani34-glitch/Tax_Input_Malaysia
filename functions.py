import pandas as pd
from pathlib import Path


# ==========================================
# FILE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

USERS_FILE = BASE_DIR / "users.csv"
TAX_RECORDS_FILE = BASE_DIR / "tax_records.csv"


# ==========================================
# CSV COLUMN NAMES
# ==========================================

USER_COLUMNS = [
    "User ID",
    "IC Number",
    "Password"
]

TAX_COLUMNS = [
    "User ID",
    "Test Case ID",
    "Year of Assessment",
    "Annual Income",
    "Total Tax Relief",
    "Chargeable Income",
    "Tax Before Rebate",
    "Tax Rebate",
    "Final Tax Payable"
]


# ==========================================
# MALAYSIAN INCOME TAX RATES
# ==========================================

TAX_BANDS = [
    (5000, 0.00),
    (20000, 0.01),
    (35000, 0.03),
    (50000, 0.06),
    (70000, 0.11),
    (100000, 0.19),
    (400000, 0.25),
    (600000, 0.26),
    (2000000, 0.28),
    (float("inf"), 0.30)
]


# ==========================================
# CREATE & READ CSV SAFELY
# ==========================================

def ensure_csv_files():

    if not USERS_FILE.exists() or USERS_FILE.stat().st_size == 0:
        pd.DataFrame(columns=USER_COLUMNS).to_csv(
            USERS_FILE, index=False
        )

    if not TAX_RECORDS_FILE.exists() or TAX_RECORDS_FILE.stat().st_size == 0:
        pd.DataFrame(columns=TAX_COLUMNS).to_csv(
            TAX_RECORDS_FILE, index=False
        )


def read_csv_safe(file_path, columns, dtype=None):

    ensure_csv_files()

    try:
        df = pd.read_csv(file_path, dtype=dtype)
        for col in columns:
            if col not in df.columns:
                df[col] = pd.NA
        return df[columns]
    except pd.errors.EmptyDataError:
        df = pd.DataFrame(columns=columns)
        df.to_csv(file_path, index=False)
        return df


# ==========================================
# VALIDATE USER ID & IC NUMBER
# ==========================================

def valid_user_id(user_id):

    return str(user_id).strip() != ""


def valid_ic(ic_number):

    ic_clean = str(ic_number).replace("-", "").strip()

    return ic_clean.isdigit() and len(ic_clean) == 12


# ==========================================
# USER REGISTRATION
# ==========================================

def register_user(user_id, ic_number):

    user_id_clean = str(user_id).strip()
    ic_clean = str(ic_number).replace("-", "").strip()

    if not valid_user_id(user_id_clean):
        return False, "User ID cannot be empty."

    if not valid_ic(ic_clean):
        return False, "Invalid IC Number. Enter 12 digits."

    users_df = read_csv_safe(USERS_FILE, USER_COLUMNS, dtype=str)

    existing_ids = users_df["User ID"].dropna().astype(str).str.strip().tolist()
    if user_id_clean in existing_ids:
        return False, "User ID already exists."

    password = ic_clean[-4:]

    new_user = pd.DataFrame([
        {
            "User ID": user_id_clean,
            "IC Number": ic_clean,
            "Password": password
        }
    ])

    users_df = pd.concat(
        [users_df, new_user],
        ignore_index=True
    )

    users_df.to_csv(USERS_FILE, index=False)

    return True, "Registration Successful!"


# ==========================================
# USER LOGIN
# ==========================================

def authenticate_user(user_id, password):

    users_df = read_csv_safe(USERS_FILE, USER_COLUMNS, dtype=str)

    user_id_clean = str(user_id).strip()
    password_clean = str(password).strip()

    user_record = users_df[
        users_df["User ID"].fillna("").astype(str).str.strip() == user_id_clean
    ]

    if user_record.empty:
        return False

    saved_password = str(user_record.iloc[0]["Password"]).strip()
    ic_number = str(user_record.iloc[0]["IC Number"]).strip()

    # Fallback if Password column was empty on an old row
    if not saved_password or saved_password.lower() == "nan":
        saved_password = ic_number[-4:]

    return password_clean == saved_password


# ==========================================
# CALCULATE PROGRESSIVE TAX
# ==========================================

def calculate_progressive_tax(chargeable_income):

    tax = 0
    previous_limit = 0

    for upper_limit, rate in TAX_BANDS:

        if chargeable_income > previous_limit:

            taxable_amount = (
                min(chargeable_income, upper_limit)
                - previous_limit
            )

            tax += taxable_amount * rate

        else:
            break

        previous_limit = upper_limit

    return tax


# ==========================================
# CALCULATE INCOME TAX
# ==========================================

def calculate_tax(annual_income, total_relief):

    annual_income = float(annual_income)
    total_relief = float(total_relief)

    if annual_income < 0 or total_relief < 0:
        raise ValueError("Income and relief cannot be negative.")

    chargeable_income = max(
        0,
        annual_income - total_relief
    )

    tax_before_rebate = calculate_progressive_tax(
        chargeable_income
    )

    if chargeable_income <= 35000:
        tax_rebate = 400
    else:
        tax_rebate = 0

    final_tax = max(
        0,
        tax_before_rebate - tax_rebate
    )

    return {
        "Chargeable Income": chargeable_income,
        "Tax Before Rebate": tax_before_rebate,
        "Tax Rebate": tax_rebate,
        "Final Tax Payable": final_tax
    }


# ==========================================
# CREATE TAX RECORD
# ==========================================

def make_tax_record(
    user_id,
    annual_income,
    total_relief,
    tax_result,
    test_case_id=""
):

    return {
        "User ID": user_id,
        "Test Case ID": test_case_id,
        "Year of Assessment": 2026,
        "Annual Income": annual_income,
        "Total Tax Relief": total_relief,
        "Chargeable Income": tax_result["Chargeable Income"],
        "Tax Before Rebate": tax_result["Tax Before Rebate"],
        "Tax Rebate": tax_result["Tax Rebate"],
        "Final Tax Payable": tax_result["Final Tax Payable"]
    }


# ==========================================
# SAVE TAX RECORDS
# ==========================================

def save_tax_records(new_records):

    if isinstance(new_records, dict):
        new_records = pd.DataFrame([new_records])

    if not isinstance(new_records, pd.DataFrame):
        new_records = pd.DataFrame(new_records)

    new_records = new_records.reindex(columns=TAX_COLUMNS)

    existing_df = read_csv_safe(TAX_RECORDS_FILE, TAX_COLUMNS)

    if existing_df.empty:
        combined_df = new_records.copy()
    elif new_records.empty:
        combined_df = existing_df.copy()
    else:
        combined_df = pd.concat(
            [existing_df, new_records],
            ignore_index=True
        )

    combined_df.to_csv(
        TAX_RECORDS_FILE,
        index=False
    )


# ==========================================
# RETRIEVE TAX RECORDS
# ==========================================

def retrieve_tax_records(user_id):

    tax_df = read_csv_safe(TAX_RECORDS_FILE, TAX_COLUMNS)

    user_records = tax_df[
        tax_df["User ID"].fillna("").astype(str).str.strip() == str(user_id).strip()
    ]

    return user_records


# ==========================================
# INPUT VALIDATION
# ==========================================

def get_non_negative_number(message):

    while True:

        try:

            value = float(input(message))

            if value < 0:
                print("Please enter a non-negative number.")

            else:
                return value

        except ValueError:

            print("Invalid input. Please enter a number.")


# ==========================================
# DISPLAY TAX RESULTS
# ==========================================

def display_currency_results(tax_result):

    print("\n========== TAX CALCULATION RESULTS ==========")

    print(
        "Chargeable Income: RM",
        format(tax_result["Chargeable Income"], ",.2f")
    )

    print(
        "Tax Before Rebate: RM",
        format(tax_result["Tax Before Rebate"], ",.2f")
    )

    print(
        "Tax Rebate: RM",
        format(tax_result["Tax Rebate"], ",.2f")
    )

    print(
        "Final Tax Payable: RM",
        format(tax_result["Final Tax Payable"], ",.2f")
    )

    print("=============================================")


# ==========================================
# FIVE TAX TEST CASES
# ==========================================

def run_test_cases(save=True):

    test_cases = [
        {
            "Test Case ID": "T01",
            "Annual Income": 9000,
            "Total Tax Relief": 9000
        },
        {
            "Test Case ID": "T02",
            "Annual Income": 40000,
            "Total Tax Relief": 9000
        },
        {
            "Test Case ID": "T03",
            "Annual Income": 65000,
            "Total Tax Relief": 14000
        },
        {
            "Test Case ID": "T04",
            "Annual Income": 120000,
            "Total Tax Relief": 18000
        },
        {
            "Test Case ID": "T05",
            "Annual Income": 83000,
            "Total Tax Relief": 12000
        }
    ]

    results = []

    for case in test_cases:

        income = case["Annual Income"]
        relief = case["Total Tax Relief"]

        tax_result = calculate_tax(
            income,
            relief
        )

        record = make_tax_record(
            user_id="SYSTEM_TEST",
            annual_income=income,
            total_relief=relief,
            tax_result=tax_result,
            test_case_id=case["Test Case ID"]
        )

        results.append(record)

    results_df = pd.DataFrame(
        results,
        columns=TAX_COLUMNS
    )

    if save:
        save_tax_records(results_df)

    return results_df