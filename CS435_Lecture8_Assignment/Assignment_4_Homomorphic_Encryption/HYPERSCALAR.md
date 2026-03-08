# Hyperscaler Connection — Microsoft Azure

## Overview

The homomorphic encryption workflow demonstrated in this assignment maps directly to production-grade cloud privacy services offered by Microsoft Azure. Azure is currently the most mature hyperscaler for HE workloads, providing two complementary tools.

---

## Microsoft SEAL

**Microsoft SEAL** is an open-source homomorphic encryption library developed by Microsoft Research.

- Supports two primary schemes:
  - **BFV** — Exact integer arithmetic. This is the closest analogue to the Paillier scheme used in this assignment. Ideal for payroll, bonus aggregation, and any computation requiring exact integer results.
  - **CKKS** — Approximate arithmetic on real numbers. Better suited for tasks like averaging salaries with decimal precision or running statistical models on encrypted data.

- SEAL is designed to be deployed on Azure infrastructure, allowing organisations to run HE workloads on cloud hardware **without exposing plaintext to the cloud provider** — exactly the threat model this assignment addresses.

>  [Microsoft SEAL on GitHub](https://github.com/microsoft/SEAL)

---

## Azure Confidential Computing (ACC)

For workloads where full HE is too computationally expensive, Azure offers **Azure Confidential Computing** as a complementary approach.

- Uses hardware-level **Trusted Execution Environments (TEEs)**:
  - **Intel SGX** (Software Guard Extensions)
  - **AMD SEV-SNP** (Secure Encrypted Virtualization)
- TEEs isolate and protect data in use — even from the cloud provider — at the hardware level rather than through mathematical encryption.

---

## When to Use Which

| Scenario | Recommended Approach |
|----------|----------------------|
| Summing encrypted bonuses (this assignment) | HE via Microsoft SEAL |
| Averaging salaries with decimal values | HE via SEAL (CKKS scheme) |
| Running ML inference on private data | Azure Confidential Computing (TEE) |
| Complex non-linear operations | Azure Confidential Computing (TEE) |

Microsoft's own guidance is to use HE when the computation is **simple and linear** (e.g., summation, averaging), and shift to TEEs when the computation is **complex or non-linear** (e.g., full ML pipelines), since HE carries significant performance overhead for such operations.

---

## References

>  [Azure Confidential Computing Documentation](https://learn.microsoft.com/en-us/azure/confidential-computing/)  
>  [Microsoft SEAL on GitHub](https://github.com/microsoft/SEAL)  
