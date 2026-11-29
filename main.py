# ==========================================
# MALAYSIAN TAX INPUT PROGRAM
# YEAR OF ASSESSMENT 2026
# ==========================================

import pandas as pd

from functions import (
    ensure_csv_files,
    register_user,
    authenticate_user,
    calculate_tax,
    make_tax_record,
    save_tax_records,
    retrieve_tax_records,
    get_non_negative_number,
    display_currency_results,
    run_test_cases
)


# ==========================================
# USER REGISTRATION
# ==========================================

def registration_menu():

    print("\n========== USER REGISTRATION ==========")

    user_id = input("Create User ID: ")
    ic_number = input("Enter 12-digit IC Number: ")

    success, message = register_user(user_id, ic_number)

    print(message)

    if success:
        print("Your password is the last 4 digits of your IC number.")


# ==========================================
# USER LOGIN
# ==========================================

def login_menu():

    print("\n========== USER LOGIN ==========")

    user_id = input("Enter User ID: ")
    password = input("Enter Password: ")

    success = authenticate_user(user_id, password)

    if success:

        print("\nLogin Successful!")
        print("Welcome,", user_id)

        user_dashboard(user_id)

    else:

        print("\nInvalid User ID or Password.")
        print("Please try again.")


# ==========================================
# USER DASHBOARD
# ==========================================

def user_dashboard(user_id):

    while True:

        print("\n========== USER DASHBOARD ==========")
        print("1. Calculate Income Tax")
        print("2. View Tax Records")
        print("3. Logout")

        choice = input("Enter your choice: ").strip()

        # ----------------------------------
        # CALCULATE INCOME TAX
        # ----------------------------------

        if choice == "1":

            print("\n========== TAX CALCULATION ==========")

            annual_income = get_non_negative_number(
                "Enter Annual Income (RM): "
            )

            total_relief = get_non_negative_number(
                "Enter Total Tax Relief (RM): "
            )

            tax_result = calculate_tax(
                annual_income,
                total_relief
            )

            display_currency_results(tax_result)

            tax_record = make_tax_record(
                user_id=user_id,
                annual_income=annual_income,
                total_relief=total_relief,
                tax_result=tax_result
            )

            tax_df = pd.DataFrame([tax_record])

            print("\n========== TAX RECORD ==========")
            print(tax_df.to_string(index=False))

            save_tax_records(tax_df)

            print("\nTax record saved successfully!")

        # ----------------------------------
        # VIEW TAX RECORDS
        # ----------------------------------

        elif choice == "2":

            print("\n========== TAX RECORDS ==========")

            records = retrieve_tax_records(user_id)

            if records.empty:

                print("No tax records found.")

            else:

                print(records.to_string(index=False))

        # ----------------------------------
        # LOGOUT
        # ----------------------------------

        elif choice == "3":

            print("\nLogged out successfully!")
            break

        else:

            print("Invalid choice. Please select 1, 2 or 3.")


# ==========================================
# MAIN MENU
# ==========================================

def main():

    try:
        ensure_csv_files()
    except Exception as e:
        print(f"Warning: Unable to initialize CSV files ({e}).")

    while True:

        print("\n==========================================")
        print("       MALAYSIAN TAX INPUT PROGRAM")
        print("          YEAR OF ASSESSMENT 2026")
        print("==========================================")

        print("1. Register")
        print("2. Login")
        print("3. Run Five Tax Test Cases")
        print("4. Exit")

        choice = input("\nEnter your choice: ").strip()

        # ----------------------------------
        # REGISTER
        # ----------------------------------

        if choice == "1":

            registration_menu()

        # ----------------------------------
        # LOGIN
        # ----------------------------------

        elif choice == "2":

            login_menu()

        # ----------------------------------
        # RUN FIVE TEST CASES
        # ----------------------------------

        elif choice == "3":

            print("\n========== FIVE TAX TEST CASES ==========")

            try:
                results = run_test_cases(save=True)
                print(results.to_string(index=False))
                print("\nFive test cases completed successfully!")
                print("Test results saved in tax_records.csv.")
            except Exception as e:
                print(f"Failed to run test cases: {e}")

        # ----------------------------------
        # EXIT
        # ----------------------------------

        elif choice == "4":

            print("\nThank you for using Malaysian Tax Input Program!")
            print("Program terminated.")
            break

        else:

            print("\nInvalid choice. Please enter 1, 2, 3 or 4.")


# ==========================================
# RUN PROGRAM
# ==========================================

if __name__ == "__main__":

    main()