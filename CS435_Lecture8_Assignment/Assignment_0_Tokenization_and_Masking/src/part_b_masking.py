"""
Scenario: E-commerce order system — support team view.
- Loads the tokenized orders (output of Part A)
- Applies masking rules so customer support can work without seeing secrets
- Produces: support_view.csv
- Logs one safe allowed detokenization + one blocked attempt
"""

import pandas as pd
import re
import os

# When run standalone, execute Part A first to get the dependencies
# Handle both standalone execution and execution from main.py
try:
    # Try relative import first (when run from main.py)
    from src.part_a_tokenization import main as run_part_a, DeTokenizeCard
except ImportError:
    # Fall back to direct import (when run standalone)
    from part_a_tokenization import main as run_part_a, DeTokenizeCard


# ─────────────────────────────────────────────────────────────────────────────
# MASKING FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────


def mask_email(email: str) -> str:
    """
    Partial email mask.
    alice.nguyen42@email.com  →  a***@email.com
    Shows: first character of local part + domain (no username details).
    """
    email = str(email).strip()
    if "@" not in email:
        return "***@***.***"
    local, domain = email.split("@", 1)
    if len(local) == 0:
        return f"*@{domain}"
    masked_local = local[0] + "***"
    return f"{masked_local}@{domain}"


def mask_phone(phone: str) -> str:
    """
    Partial phone mask.
    +1-312-555-0142  →  +1-312-***-****
    Shows country code + area code only; hides subscriber number.
    """
    phone = str(phone).strip()
    # Detect country code prefix (+1-...)
    match = re.match(r"(\+\d+[-\s]?)(\d{3})(.*)", phone)
    if match:
        country, area, _ = match.groups()
        return f"{country}{area}-***-****"
    # Fallback: just hide everything after first 3 digits
    digits = re.sub(r"\D", "", phone)
    if len(digits) >= 3:
        return f"({digits[:3]}) ***-****"
    return "***-****"


def mask_card_display(card_last4: str) -> str:
    """
    Format card_last4 into the familiar masked display string.
    card_last4 = '0366'  →  '**** **** **** 0366'
    This is the industry-standard display format (e.g., Stripe dashboard).
    """
    return f"**** **** **** {str(card_last4).strip()}"


def mask_token_display(token: str) -> str:
    """
    Show just the first 8 chars of the token so support can reference it
    in tickets without exposing the full token string.
    TKN-A3F8...  (truncated)
    """
    return token[:8] + "..." if len(token) > 8 else token


# ─────────────────────────────────────────────────────────────────────────────
# BUILD SUPPORT VIEW
# ─────────────────────────────────────────────────────────────────────────────


def build_support_view(tokenized_df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply masking rules to produce a support-friendly view.

    What support CAN see (needed to assist customers):
      order_id        – to look up the order
      customer_name   – to greet / identify the customer
      email (masked)  – to confirm identity without seeing full address
      phone (masked)  – to confirm identity without seeing full number
      card_display    – masked card (last 4 only, formatted)
      billing_zip     – to confirm billing address
      amount          – to confirm what was charged
      token_ref       – truncated token for internal ticket reference

    What support CANNOT see:
      full email, full phone, full card_token (vault key)
    """
    sv = tokenized_df.copy()

    sv["email_masked"] = sv["email"].apply(mask_email)
    sv["phone_masked"] = sv["phone"].apply(mask_phone)
    sv["card_display"] = sv["card_last4"].apply(mask_card_display)
    sv["token_ref"] = sv["card_token"].apply(mask_token_display)

    # Keep only the safe columns in the correct order
    support_columns = [
        "order_id",
        "customer_name",
        "billing_zip",
        "amount",
        "email_masked",
        "card_display",
        "phone_masked",
        "token_ref",
    ]

    return sv[support_columns].copy()


# ─────────────────────────────────────────────────────────────────────────────
# SAFE LOGGING DEMO
# ─────────────────────────────────────────────────────────────────────────────


def safe_log_demo(vault, sample_token: str):
    """
    Demonstrate safe logging:
    - One allowed detokenization (payment_processor)
    - One blocked attempt (customer_support)
    Full card numbers are NEVER printed to the log.
    """

    print("\n── Safe Log Demo ────────────────────────────────────────────────")
    print(f"  Token reference: {sample_token[:8]}...")

    # Allowed: payment_processor
    try:
        real = DeTokenizeCard(sample_token, vault, role="payment_processor")
        # Log only a safe representation — last 4 digits only
        print(
            f"  [LOG] DETOKENIZE | role=payment_processor | status=SUCCESS "
            f"| card=****{real[-4:]} | token_ref={sample_token[:8]}..."
        )
    except Exception as e:
        print(
            f"  [LOG] DETOKENIZE | role=payment_processor | status=ERROR | reason={e}"
        )

    # Blocked: customer_support
    try:
        DeTokenizeCard(sample_token, vault, role="customer_support")
        print(
            "  [LOG] DETOKENIZE | role=customer_support  | status=ERROR — should have been blocked!"
        )
    except PermissionError:
        print(
            f"  [LOG] DETOKENIZE | role=customer_support  | status=DENIED "
            f"| reason=role not in approved list | token_ref={sample_token[:8]}..."
        )

    print("────────────────────────────────────────────────────────────────\n")


# ─────────────────────────────────────────────────────────────────────────────
# VERIFICATION
# ─────────────────────────────────────────────────────────────────────────────


def verify_support_view(support_df: pd.DataFrame, raw_emails: list, raw_phones: list):
    """Confirm no raw sensitive values leaked into the support view CSV."""
    csv_text = support_df.to_csv(index=False)
    issues = []

    for email in raw_emails:
        # Full email (local part longer than 1 char) should not appear
        if len(email) > 5 and email in csv_text:
            issues.append(f"Raw email found: {email[:4]}...")

    for phone in raw_phones:
        # Full phone digits should not appear as a continuous string
        digits = re.sub(r"\D", "", phone)
        if len(digits) >= 10 and digits[-4:] in csv_text and digits[:-4] in csv_text:
            issues.append(f"Possibly full phone found: {phone[:7]}...")

    if issues:
        for issue in issues:
            print(f"  ⚠️  {issue}")
        return False
    return True


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────


def run(tokenized_df: pd.DataFrame, vault, raw_df: pd.DataFrame, output_dir="../Data"):
    os.makedirs(output_dir, exist_ok=True)

    # Build support view
    print("Applying masking rules...")
    support_df = build_support_view(tokenized_df)

    # Save
    support_path = os.path.join(output_dir, "support_view.csv")
    support_df.to_csv(support_path, index=False)
    print(f"Support view saved: {support_path}")

    # Preview
    print("\nSupport View (first 5 columns):")
    print(support_df.iloc[:, :5].to_string(index=False))

    # Verification
    print("\nVerifying data security...")
    clean = verify_support_view(
        support_df,
        raw_emails=raw_df["email"].tolist(),
        raw_phones=raw_df["phone"].tolist(),
    )
    print(
        f"Security check: {'PASS - no sensitive values exposed' if clean else 'FAIL - sensitive data detected!'}"
    )

    # Safe log demo
    sample_token = tokenized_df["card_token"].iloc[0]
    safe_log_demo(vault, sample_token)

    return support_df


if __name__ == "__main__":
    ORDERS_PATH = "Data/orders.csv"
    tokenized_df, vault = run_part_a(ORDERS_PATH)
    raw_df = pd.read_csv(ORDERS_PATH)
    run(tokenized_df, vault, raw_df, output_dir="Data")
