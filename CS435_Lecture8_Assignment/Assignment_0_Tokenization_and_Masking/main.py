import time

import pandas as pd
from src.part_a_tokenization import main as tokenize_orders, DeTokenizeCard
from src.part_b_masking import run as mask_orders

"""
Scenario
You are building part of an e-commerce order system. The store processes customer contact 
details and payment information. Different teams need different access: the payment processor 
needs the real card number to charge the card; customer support only needs enough to identify 
the order; analytics/AI reporting should never receive full card numbers or full contact details. 
You are given a CSV file orders.csv with columns: order_id, customer_name, email, phone, 
card_number, billing_zip, amount
"""


def make_order():
    """
    Create a sample order CSV file with raw card data for testing.
    """
    print("Creating sample order data...")

    order_data = pd.DataFrame(
        [
            {
                "order_id": "ORD-001",
                "customer_name": "Azfar",
                "email": "azfar@example.com",
                "phone": "555-1234",
                "card_number": "4111111111111111",
                "billing_zip": "12345",
                "amount": 999.99,
            }
        ]
    )
    order_data.to_csv("Data/orders.csv", index=False)
    print("Sample order created: Data/orders.csv")

    return "Data/orders.csv"


def demonstrate_access_control(tokenized_df, vault):
    """
    Demonstrate role-based access control for detokenization.
    Same token, different outcomes based on user role.
    """
    # Get sample token from the tokenized data
    sample_token = tokenized_df["card_token"].iloc[0]

    print(f"Testing access control with token: {sample_token[:8]}...")
    print("\nScenario 1 - Authorized Role (payment_processor):")

    try:
        original_card = DeTokenizeCard(sample_token, vault, "payment_processor")
        if original_card:
            print(f"  ✓ SUCCESS: Access granted")
            print(f"  ✓ Retrieved card details: ****{original_card[-4:]}")
            print(f"  ✓ Role 'payment_processor' is authorized")
    except Exception as e:
        print(f"  ✗ ERROR: {e}")

    print("\nScenario 2 - Unauthorized Role (customer_support):")

    try:
        DeTokenizeCard(sample_token, vault, "customer_support")
        print("  ✗ ERROR: Should have been blocked!")
    except PermissionError as e:
        print(f"  ✓ BLOCKED: Access denied")
        print(f"  ✓ Role 'customer_support' is not authorized")
        print(f"  ✓ Security policy enforced successfully")
    except Exception as e:
        print(f"  ✗ UNEXPECTED ERROR: {e}")

    print("\nAccess control working correctly - sensitive data protected!")


def main():
    """
    Funtion makes a sample order then calls the tokenization function.
    Calls the tokenization function which
          - reads the orders.csv file
          - Validates if the card number is in correct format
          - Checks if the card number has already been tokenized (using the vault)
          - If not tokenized, generates a new token and adds it to the vault
          - If already tokenized, reuses the existing token
          - Saves the updated vault and the tokenized orders to new CSV files named `tokenize_vault.csv` and `tokenized_orders.csv` respectively.
          - Returns the tokenized dataframe and the vault dataframe for further use.
    Calls the Masking function which
          - Reads the tokenized orders and the vault
          - Applies masking rules to produce a support-friendly view
          - Saves the support view to a new CSV file named `support_view.csv`

    """
    print("========================================")
    print("Payment Tokenization & Masking System")
    print("========================================")

    print("\nStep 1: Creating sample order data")
    print("-" * 40)
    orders_path = make_order()
    
    time.sleep(0.5)  # Just to create a small pause for better readability of the output

    print("\nStep 2: Tokenization Process")
    print("-" * 40)
    print("Processing card numbers and generating secure tokens...")
    tokenized_df, vault = tokenize_orders(orders_path)

    time.sleep(0.4)  # Just to create a small pause for better readability of the output

    print("\nStep 3: Masking Process")
    print("-" * 40)
    print("Creating support-friendly masked view...")
    raw_df = pd.read_csv(orders_path)
    mask_orders(tokenized_df, vault, raw_df, output_dir="Data")

    time.sleep(0.3)  # Just to create a small pause for better readability of the output

    print("\nStep 4: Role-Based Access Control Demo")
    print("-" * 40)
    demonstrate_access_control(tokenized_df, vault)

    print("\n========================================")
    print("Process Complete!")
    print("Generated files:")
    print("  - Data/tokenize_vault.csv (secure token vault)")
    print("  - Data/tokenized_orders.csv (tokenized data)")
    print("  - Data/support_view.csv (masked support view)")
    print("========================================")


if __name__ == "__main__":
    main()
