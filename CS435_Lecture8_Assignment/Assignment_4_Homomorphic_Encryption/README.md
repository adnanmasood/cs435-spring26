# Assignment 4: Homomorphic Encryption

**Group Members:** 

-Noorulain Hashmi

-Muhammad Hassan

-Syeda Wania Hussain


## What This Assignment Is About

A company wants a cloud server to compute the **total monthly bonus payout** across all employees — without the server ever seeing any individual bonus amount.

**Solution:** Homomorphic Encryption using the **Paillier scheme**.

| Step       | Who             | What Happens                                        |
|------------|-----------------|-----------------------------------------------------|
| Encrypt    | Client          | Each bonus is encrypted using the public key        |
| Send       | Client → Server | Only ciphertexts are transmitted — no plaintext     |
| Aggregate  | Server          | Homomorphic addition on ciphertexts (no decryption) |
| Decrypt    | Client          | Private key reveals the correct total               |

> The server does **real math** on data it **cannot read**. That is the core promise of homomorphic encryption.

## How to Run

1. Upload `assignment4_homomorphic_encryption.ipynb` to [Google Colab](https://colab.research.google.com)
2. Click **Runtime → Run all**
3. The first cell installs `phe` automatically

##  What to Expect

### Step-by-step output

| Step                   | Output |
|------------------------|--------|
| Dataset                | Table of 10 employees with bonus amounts in cents and USD                  |
| Key Generation         | Paillier 1024-bit keypair generated; private key stays client-side         |
| Encryption             | Each bonus encrypted — ciphertext previews printed alongside plaintext     |
| Server Aggregation     | Server prints received types (`EncryptedNumber`) and returns encrypted sum |
| Decryption             | Client decrypts and prints the total in cents and dollars                  |
| Verification           | `PASS` if decrypted sum matches plain sum                                  |
| Privacy Analysis       | Box diagram showing what the server can and cannot learn                   |
| Plot                   | `bonus_analysis.png` saved — two-panel chart described below               |


### Plot: `bonus_analysis.png`
- **Left panel** — Bar chart of individual employee bonuses (visible to client only)
- **Right panel** — Horizontal chart showing what the server can vs. cannot learn (green = knows, red = does not know)

## Key Concepts Demonstrated

- **Paillier scheme** — An additive homomorphic encryption system: `Enc(a) + Enc(b)` decrypts to `a + b`
- **Semantic security** — Encrypting the same value twice produces different ciphertexts (random padding), preventing the server from guessing values by comparison
- **Client/Server boundary** — Enforced in code: `private_key` is never passed into any server function
