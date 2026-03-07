import pandas as pd

from src.part_a_tokenization import main as run_tokenization, DeTokenizeCard

def run_simple_test():
    print("--- STEP 1: Setting up Azfar's Order ---")
    # Create a single order for Azfar
    order_data = pd.DataFrame([{
        "order_id": "ORD-Azfar-01",
        "customer_name": "Azfar",
        "product": "MacBook Air",
        "email": "azfar@example.com",
        "phone": "555-123-9876",
        "card_number": "4111222233334444", # Raw Visa Card
        "amount": 999.99
    }])
    order_data.to_csv("orders.csv", index=False)
    print("Created 'orders.csv' with raw card data.\n")

    print("--- STEP 2: Running Tokenization ---")
 
    run_tokenization("orders.csv")
    print("Tokenization complete!\n")

    print("--- STEP 3: Verifying the Outputs ---")
    tokenized_df = pd.read_csv("tokenized_orders.csv")
    vault_df = pd.read_csv("Data/tokenize_vault.csv")
    
    # Check if the raw card is gone and the token is there
    if "card_number" not in tokenized_df.columns and "card_token" in tokenized_df.columns:
        token = tokenized_df.iloc[0]["card_token"]
        print(f"SUCCESS: Raw card removed! Token generated: {token}")
    else:
        print("FAIL: Tokenization didn't format the columns correctly.")
    print(f"Vault check: Vault contains {len(vault_df)} entry.\n")

    print("--- STEP 4: Testing Detokenization (Role-Based Access) ---")
    # 1. Allowed Role
    try:
        recovered_card = DeTokenizeCard(token, vault_df, role="payment_processor")
        print(f"ALLOWED (Payment Processor): Successfully retrieved raw card -> {recovered_card}")
    except Exception as e:
        print(f"ERROR: Payment processor failed -> {e}")

    # 2. Blocked Role
    try:
        DeTokenizeCard(token, vault_df, role="customer_support")
        print("FAIL: Customer support should have been blocked!")
    except PermissionError as e:
        print(f"BLOCKED (Customer Support): Access successfully denied! -> {e}\n")


if __name__ == "__main__":
    run_simple_test()