# Assignment 0 - Tokenization and Masking
---

## Assignment Overview

### Group Members
- [Muhammad Anas](https://github.com/AlphaAnas)
- [Azfar Ali](https://github.com/azfar-19)
- [Bilal Ahmed](https://github.com/bilalahmedss)

### Assigned Technique
- Tokenization and Masking for secure payment data handling

### Real-World Problem Addressed
- Protects sensitive payment card data in e-commerce systems while allowing support teams to assist customers without exposing full card numbers, personal information, or violating PCI-DSS compliance requirements.

### Execution Instructions for Instructor
- Please refer to the [Project Setup and Running Guide](#project-setup-and-running-guide) section below for detailed installation and execution instructions.


### Expected Demo Output
- Generated files: `Data/orders.csv`, `Data/orders_tokenized.csv`, `Data/token_vault.csv`, `Data/support_view.csv`
- Console output showing successful tokenization, masking rules applied, role-based access control demos, and security verification passes
For details refer to the [Part a - Tokenization Examples](#part-a---tokenization-examples) and [Part b - Masking Examples](#part-b---masking-examples) sections below.

---

## Introduction
This repository contains implementation of tokenization and masking techniques in a payment system.
The tokenization part works by replacing sensitive data with unique identification symbols that retain all the essential information about the data without compromising its security. It receives input file `orders.csv` and generates files `orders_tokenized.csv` - the tokenized orders and `token_vault.csv` - the token vault. The masking part involves obscuring specific data elements to protect sensitive information while still allowing for necessary processing. It generates `support_view.csv` - the masked view for support team.


## Project Setup and Running Guide

### 1. Clone the Repository

```bash
git clone https://github.com/adnanmasood/cs435-spring26.git
cd CS435_Lecture8_Assignment/Assignment_0_Tokenization_and_Masking
```

---

### 2. Create Virtual Environment

```bash
python -m venv venv
```

---

### 3. Activate the Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux / Mac

```bash
source venv/bin/activate
```

---

### 4. Install Project Dependencies

The project uses **`requirements.txt`** to define dependencies.

```bash
pip install -r requirements.txt
```
Run from root directory where `requirements.txt` is located.

This command reads the `requirements.txt` file and installs all required packages automatically.

### 5. Run the Code

To run the entire tokenization and masking process, simply execute the main script:

```bash
python main.py
```
This will first make a sample `orders.csv` file in the `Data` directory, then run the tokenization and masking steps sequentially, generating the output files in the same directory.

For further details on the tokenization and masking implementations, you can refer to the respective scripts in the `src` directory: `part_a_tokenization.py` and `part_b_masking.py`.

### 6. For Running Single Files for more granular control, you can run the tokenization and masking scripts separately:

Start the code by starting with generating orders.csv file by running the file [generate_synthetic_data.py](Data/generate_synthetic_data.py)

```bash
python Data/generate_synthetic_data.py
```
 which will create the `orders.csv` file in the `Data` directory with columns:

| order_id | customer_name | email | card_number | billing_zip | amount | phone_number |
| -------- | ------------- | ----- | ----------- | ----------- | ------ | ------------ |

Then, you can run the tokenization and masking scripts:

To run Part A (Tokenization):

```bash
python src/part_a_tokenization.py
```
To run Part B (Masking):

```bash
python src/part_b_masking.py
```

Running part A will generate `orders_tokenized.csv` and `token_vault.csv` in the `Data` directory. Running part B will generate `support_view.csv` in the same directory.


---
## Part a - Tokenization Examples
The file [part_a_tokenization.py](src/part_a_tokenization.py) contains the implementation of tokenization. It takes `orders.csv` as input and produces `orders_tokenized.csv` and `token_vault.csv`. The tokenization process replaces sensitive data (like card numbers) with tokens, which are stored securely in the vault.
The vault enforces role-based access control, allowing only authorized roles (`admin` and `payment_processor`) to detokenize and retrieve the original card information, while blocking unauthorized roles (e.g., `analyst`).

### Example
Given an order with card number `1234 5678 9012 0366`, the tokenization process might generate a token like `TKN-F63E8366D5C04253...` and store the mapping in the vault. When a user with the `payment_processor` role attempts to detokenize, they can retrieve the original card number, while a user with the `analyst` role would be denied access.


### Detokenization Examples

**Allowed — `payment_processor` role:**
```
[payment_processor]  ALLOWED  → Card: **** **** **** 0366
[LOG] DETOKENIZE | role=payment_processor | status=SUCCESS | card=****0366 | token_ref=TKN-F63E...
```

**Blocked — `analyst` role:**
```
[analyst]            BLOCKED  → Role 'analyst' is NOT authorized to detokenize. Approved roles: {'admin', 'payment_processor'}
[LOG] DETOKENIZE | role=customer_support  | status=DENIED | reason=role not in approved list | token_ref=TKN-F63E...
```

---

### Tokenization vs Masking

| Aspect               | Tokenization                                             | Masking                                           |
| -------------------- | -------------------------------------------------------- | ------------------------------------------------- |
| **Purpose**          | Replace value with opaque stand-in; original recoverable | Partially hide a value for safe human viewing     |
| **Reversible?**      | Yes — via vault, role-guarded                            | No — one-way only                                 |
| **Primary consumer** | Downstream systems (payment processor)                   | Humans (support agents, reports)                  |
| **Output example**   | `TKN-F63E8366D5C04253...`                                | `**** **** **** 0366` / `a***@email.com`          |
| **Risk if leaked**   | Token is useless without vault access                    | Partial info visible but not exploitable          |
| **PCI-DSS scope**    | Removes card from PCI scope entirely                     | Reduces exposure; card still technically in scope |

**Rule of thumb:** If a downstream system needs to *use* the original value later, tokenize it. If a human just needs to *see* enough to do their job, mask it.



## Part b - Masking Examples
The file [part_b_masking.py](src/part_b_masking.py) contains the implementation of masking. It takes the tokenized data from Part A and produces a masked view for the support team in `support_view.csv`. The masking process obscures sensitive information while still allowing support agents to assist customers effectively. For example, email addresses are masked to show only the first character and domain, and card numbers are masked to show only the last four digits.

### Example
Given an order with email `john.doe@example.com`, the masking process might produce a masked version like `j***@example.com` in the support view. Similarly, a card number like `1234 5678 9012 0366` would be masked to `**** **** **** 0366`.

### Masking Examples
**Email Masking:**
```Original: john.doe@example.com
Masked: j***@example.com
```

**Card Number Masking:**
```Original: 1234 5678 9012 0366
Masked: **** **** **** 0366
```
**Phone Number Masking:**
```Original: 555-123-4567
Masked: ***-***-4567
```
---
## Cloud Counterpart Technologies

### AWS Payment Cryptography

The closest native AWS equivalent to the `TokenVault` class built in this lab is **AWS Payment Cryptography** — a fully managed service that provides HSM-backed (FIPS 140-2 Level 3) cryptographic operations specifically designed for payment data protection. Rather than maintaining an in-memory vault or a self-managed database of token-to-card mappings, a real organization would call the AWS Payment Cryptography API to generate and store tokens for Primary Account Numbers (PANs). The service handles key generation, key rotation, and secure storage entirely within certified hardware — meaning the merchant's application infrastructure never touches the real card number at all, which removes it from PCI-DSS scope entirely. This is functionally identical to what our `TokenizeCard()` and `DeTokenizeCard()` methods do, but backed by hardware-grade security and audited compliance rather than an in-process Python dictionary.

📄 Official docs: https://docs.aws.amazon.com/payment-cryptography/latest/userguide/what-is-payment-cryptography.html

---

### Amazon Macie

**Amazon Macie** is a managed data security service that uses machine learning to automatically discover, classify, and protect sensitive data stored in AWS S3 buckets and other data stores. In the context of this lab, Macie serves as the automated enforcement layer for masking and tokenization policies — it continuously scans storage to detect if sensitive values like card numbers, SSNs, or email addresses have accidentally leaked into locations that should only contain tokenized or masked records. Where our `verify_no_raw_cards()` function performs a one-time manual check at the end of the script, Macie does this continuously and at scale across an entire organization's data infrastructure, raising alerts the moment a raw PAN appears somewhere it shouldn't. A real e-commerce platform would pair AWS Payment Cryptography (for tokenization at ingestion) with Macie (for ongoing leak detection) to maintain a complete, automated sensitive data protection pipeline.

📄 Official docs: https://docs.aws.amazon.com/macie/latest/user/what-is-macie.html


## Key Tradeoffs and Lessons Learned
- **Key tradeoff**: Tokenization provides complete security by making data useless without vault access, but requires additional infrastructure and role management. Masking is simpler to implement but still exposes partial data that could be useful for social engineering attacks.
- **Lesson learned**: The importance of layered security - combining both techniques provides optimal protection where tokenization secures data for system-to-system communication while masking protects human-readable interfaces.

