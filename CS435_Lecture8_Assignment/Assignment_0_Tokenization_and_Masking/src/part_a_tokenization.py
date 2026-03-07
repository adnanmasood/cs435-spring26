import os

import pandas as pd
import re
import secrets

# Roles permitted to recover the original card number
APPROVED_ROLES = {"payment_processor", "admin"}


def MaskCardNumber(card_num):
    """Mask card number showing only last 4 digits for security"""
    clean_card = "".join(filter(str.isdigit, str(card_num)))
    if len(clean_card) >= 4:
        return "**** **** **** " + clean_card[-4:]
    else:
        return "**** **** **** ****"


def CardAlreadyTokenized(ccNum, vault_df):
    """Check if a card number has already been tokenized in the vault"""
    # Normalize the input card number
    clean_ccNum = "".join(filter(str.isdigit, str(ccNum)))

    clean_ccNum = int(clean_ccNum)  # Convert to integer for comparison
 
    if vault_df.empty:
        return False, None

    # Check if card exists in vault
    existing_record = vault_df.loc[vault_df["card_number"] == clean_ccNum]
    print("EXISTING RECORD CHECK:", existing_record)
    if not existing_record.empty:
        print("  [LOG] Card number already tokenized, retrieving existing token.")
        token = existing_record["card_token"].values[0]
        return True, token

    return False, None


# Source - https://stackoverflow.com/a/40775759
def ValidateCreditCardNumber(ccNum):
    """
    Validate credit card number using regex patterns for different card types.
    """

    # Normalize: remove spaces, hyphens, and other non-digits
    ccNum = "".join(filter(str.isdigit, str(ccNum)))

    # validate the lenght
    if len(ccNum) < 12 or len(ccNum) > 19:
        print("Please provide a valid credit card number!")
        return False

    visaRegEx = r"^(?:4[0-9]{12}(?:[0-9]{3})?)$"
    mastercardRegEx = r"^(?:5[1-5][0-9]{14})$"
    amexpRegEx = r"^(?:3[47][0-9]{13})$"
    discovRegEx = r"^(?:6(?:011|5[0-9][0-9])[0-9]{12})$"

    isValid = False

    if re.match(visaRegEx, ccNum):
        isValid = True
    elif re.match(mastercardRegEx, ccNum):
        isValid = True
    elif re.match(amexpRegEx, ccNum):
        isValid = True
    elif re.match(discovRegEx, ccNum):
        isValid = True

    if isValid:
        print("Thank You! Valid credit card number.")
        return True
    else:
        print("Please provide a valid credit card number!")
        return False


def TokenizeCard(card_num):
    """Normalizes card number and returns a new UUID token and the cleaned card number."""
    clean_card = "".join(filter(str.isdigit, str(card_num)))
    new_token = secrets.token_urlsafe(16)
    card_tokenized = "tok_" + new_token
    return card_tokenized, clean_card


def DeTokenizeCard(token, vault, role):

    # check if token exists
    if vault.loc[vault["card_token"] == token].empty:
        return None
 

    if role not in APPROVED_ROLES:
        raise PermissionError("Unauthorized access to sensitive data.")

    elif role in APPROVED_ROLES:
        #  Retrieve original card number from vault
        original_card = vault.loc[vault["card_token"] == token, "card_number"].values[0]
        return original_card


def SaveVault(vault_df):
    vault_df.to_csv("Data/tokenize_vault.csv", index=False)


def main(orders_path):

    input_path = input("Enter the path to orders.csv (or press Enter to use default 'Data/orders.csv'): ").strip()
    if input_path:
        orders_path = input_path.strip().strip('"').strip("'")  # Remove potential quotes and spaces

    ## read the input
    df = pd.read_csv(orders_path)
    if not df.empty:
        print(f"Loaded orders file: {orders_path}")
    else:
        raise FileNotFoundError(
            "orders.csv not found. Please run generate_synthetic_data.py to create the file with synthetic data."
        )

    #  load the vault
    os.makedirs("Data", exist_ok=True)
    if (
        os.path.exists("Data/tokenize_vault.csv")
        and os.path.getsize("Data/tokenize_vault.csv") > 0
    ):
        try:
            vault = pd.read_csv("Data/tokenize_vault.csv")
            print("[LOG] Vault loaded successfully.")
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            # Handle empty or corrupted file
            print("[LOG] Vault file is empty or corrupted. Starting with an empty vault.")
            vault = pd.DataFrame(columns=["card_token", "card_number"])
    else:
        vault = pd.DataFrame(columns=["card_token", "card_number"])

    token = None
    for index, row in df.iterrows():
        card_number = str(row["card_number"]).strip()
        # Normalize card number once for consistent use
        clean_card_number = "".join(filter(str.isdigit, card_number))

        # Check correct format
        if not ValidateCreditCardNumber(card_number):
            masked_card = MaskCardNumber(card_number)
            print(f"Invalid card number: {masked_card}")
            continue  # Skip invalid card numbers

        # Check if card has already been tokenized
        already_tokenized, existing_token = CardAlreadyTokenized(
            clean_card_number, vault
        )

        if not already_tokenized:
            token, _ = TokenizeCard(clean_card_number)
            # add new entry to vault in memory
            new_row = pd.DataFrame(
                [{"card_token": token, "card_number": clean_card_number}]
            )
            vault = pd.concat([vault, new_row], ignore_index=True)
            # add card_token column to the dataframe
            df.loc[index, "card_token"] = token
            masked_card = MaskCardNumber(card_number)
            df.loc[index, "card_last4"] = masked_card[-4:]
            print(
                f"Card number {masked_card} tokenized as {(len(token) - 5) * '*'}{token[-4:]}"
            )
        else:
            masked_card = MaskCardNumber(clean_card_number)
            print(f"Card number already tokenized: {masked_card}")
            # Use existing token
            df.loc[index, "card_token"] = existing_token
            df.loc[index, "card_last4"] = masked_card[-4:]
            print(
                f"Card number {masked_card} already tokenized as {(len(existing_token) - 5) * '*'}{existing_token[-4:]}"
            )

    # Save once after processing all rows
    SaveVault(vault)
    df.drop(columns=["card_number"], inplace=True)
    df.to_csv("Data/tokenized_orders.csv", index=False)
    print("Tokenization complete. Files saved:")
    print("  - Token vault: Data/tokenize_vault.csv")
    print("  - Tokenized orders: Data/tokenized_orders.csv")


    return df, vault


if __name__ == "__main__":
    main("Data/orders.csv")
