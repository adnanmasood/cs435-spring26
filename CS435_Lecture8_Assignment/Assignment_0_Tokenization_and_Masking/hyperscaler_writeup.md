# Hyperscaler Connection: Cloud-Native Tokenization & Data Protection

**Lab:** Tokenization & Masking  
**Course:** CS435 – Privacy Enhancement Techniques, Spring 2026

---

## AWS Payment Cryptography

The closest native AWS equivalent to the `TokenVault` class built in this lab is **AWS Payment Cryptography** — a fully managed service that provides HSM-backed (FIPS 140-2 Level 3) cryptographic operations specifically designed for payment data protection. Rather than maintaining an in-memory vault or a self-managed database of token-to-card mappings, a real organization would call the AWS Payment Cryptography API to generate and store tokens for Primary Account Numbers (PANs). The service handles key generation, key rotation, and secure storage entirely within certified hardware — meaning the merchant's application infrastructure never touches the real card number at all, which removes it from PCI-DSS scope entirely. This is functionally identical to what our `TokenizeCard()` and `DeTokenizeCard()` methods do, but backed by hardware-grade security and audited compliance rather than an in-process Python dictionary.

📄 Official docs: https://docs.aws.amazon.com/payment-cryptography/latest/userguide/what-is-payment-cryptography.html

---

## Amazon Macie

**Amazon Macie** is a managed data security service that uses machine learning to automatically discover, classify, and protect sensitive data stored in AWS S3 buckets and other data stores. In the context of this lab, Macie serves as the automated enforcement layer for masking and tokenization policies — it continuously scans storage to detect if sensitive values like card numbers, SSNs, or email addresses have accidentally leaked into locations that should only contain tokenized or masked records. Where our `verify_no_raw_cards()` function performs a one-time manual check at the end of the script, Macie does this continuously and at scale across an entire organization's data infrastructure, raising alerts the moment a raw PAN appears somewhere it shouldn't. A real e-commerce platform would pair AWS Payment Cryptography (for tokenization at ingestion) with Macie (for ongoing leak detection) to maintain a complete, automated sensitive data protection pipeline.

📄 Official docs: https://docs.aws.amazon.com/macie/latest/user/what-is-macie.html
