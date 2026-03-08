# Assignment 3 — Secure Multi-Party Computation (SMPC)
### Three Hospitals, One Answer, No Raw Data Sharing
**Team:** Hussain Umer Farooqui · Mohammad Farzam Ghouri · Ahla Haider

---


## What Technique Were We Assigned?

**Additive Secret Sharing** — a form of Secure Multi-Party Computation (SMPC). Each party splits its private value into random-looking "shares" that are mathematically meaningless alone but reconstruct the true answer when combined.

---

## What This Project Does

Three hospitals each hold private patient records. They want to jointly compute:
1. The **total number of diabetic patients** across all three sites
2. The **average age** of those diabetic patients

Privacy rules prevent any hospital from sharing raw records. This project simulates
**additive secret sharing** — a form of Secure Multi-Party Computation (SMPC) — to
compute the correct global answers without any hospital ever revealing its own data.

---

## What File to Run First

Run this single file — it does everything (generates data, runs the protocol, verifies results):

    python smpc_hospitals.py

No other file needs to be run first. The three hospital CSVs are auto-generated when the script starts.

---

## How to Install Dependencies

    pip install pandas numpy

---

## Protocol Steps

### Step 1 — Data Generation
Each hospital has its own CSV file with columns `age` and `has_diabetes`.
Three synthetic datasets are generated (802, 650, and 720 patients respectively)
using fixed random seeds for reproducibility.

### Step 2 — Local Summaries
Inside each hospital's private function, two values are computed:
- `diabetic_count`: how many patients have diabetes
- `diabetic_age_sum`: the sum of ages of diabetic patients

These values **never appear in output** and are not shared directly.

### Step 3 — Secret Sharing
Each local value is split into 3 random-looking shares using `make_shares()`:
- Generate 2 random numbers in [0, MODULUS)
- Set the 3rd share so all three sum to the real value mod MODULUS
- Distribute one share to each of 3 computing parties

Each party receives one share from each hospital (3 shares total per value).
None of these shares reveal the underlying hospital data.

### Step 4 — Party Aggregation
Each computing party sums up all the shares it received:

    Party i partial total = sum of its shares from all hospitals  (mod MODULUS)

This partial total is still meaningless without the other parties' partial totals.

### Step 5 — Reconstruction
The three parties' partial totals are combined:

    global_total = (partial_0 + partial_1 + partial_2)  mod MODULUS

This recovers the true global sum. Final average age is then:

    average_age = global_diabetic_age_sum / global_diabetic_count

### Step 6 — Correctness Verification
A plain pandas calculation loads all three CSVs directly and computes the same
totals without any privacy mechanism. The SMPC results are compared against this
reference to confirm they match exactly.

---

## What Output Should Appear if the Demo Works

If everything is working correctly, the final section of the output should look like this:

    AHLA -- CORRECTNESS VERIFICATION
    ===============================================================
    Diabetic Count  | SMPC: 676      | Plain: 676      | PASS
    Age Sum         | SMPC: 36368    | Plain: 36368    | PASS
    Average Age     | SMPC: 53.7988  | Plain: 53.7988  | PASS

    Overall: ALL CHECKS PASSED -- SMPC is correct!

All three rows must show **PASS**. If any show FAIL, there is an error in the reconstruction logic.

---

## Why Shares Protect Privacy

When Hospital A's diabetic_count (e.g., 230) is split into three shares:

    Share 0: 1,847,263,748,291,033   <- looks like a random number
    Share 1: 2,938,471,029,384,756   <- looks like a random number
    Share 2: (adjusted value)         <- looks like a random number

Any single share is statistically indistinguishable from a random number.
An attacker who intercepts Party 0's share learns nothing about the real value.
Only when all three shares are combined does the true total emerge.

**What is protected:** Every individual hospital's count and age sum.

**What is revealed:** Only the global aggregate across all hospitals.
No per-hospital breakdown is ever exposed during the protocol.

---

## Modulus Choice

We use **2^61 - 1** (a Mersenne prime) = 2,305,843,009,213,693,951

- Maximum possible total: 3 hospitals x 10,000 patients x age 120 = 3,600,000
- Our modulus is ~640 trillion times larger — no wrap-around risk
- Being prime ensures clean modular arithmetic properties
- Mersenne primes allow efficient modular reduction

---

## File Structure

    smpc_hospitals.py        <- Main simulation script (run this first)
    hospital_1.csv           <- Generated synthetic hospital data
    hospital_2.csv
    hospital_3.csv
    README.md                <- This file

---

## Hyperscaler Connection — AWS Clean Rooms

For this part we looked into whether any of the big cloud providers (AWS, Google Cloud, Azure) offer something built-in that solves the same kind of problem our SMPC simulation solves — letting organizations analyze data together without actually handing over their raw records to each other.

**We found AWS Clean Rooms:**

AWS Clean Rooms is basically Amazon's answer to this problem. The way it works is that multiple organizations each upload their own data into a shared "clean room" environment on AWS. From there, they can run queries together — like counting records or computing averages, but the actual raw rows are never visible to the other party. You only ever see the final aggregated result, not anyone's individual data.

So for example, if our three hospitals used AWS Clean Rooms instead of our custom SMPC code, they'd each connect their patient dataset to a shared clean room, run a query like "count diabetic patients and average their ages across all three," and get back one answer — without Hospital A ever seeing Hospital B's records, and so on.

**How it compares to what we built:**

Both our SMPC simulation and AWS Clean Rooms are trying to solve the same problem, just in very different ways. Our approach uses actual cryptography — the secret sharing math means that even if someone intercepts the data mid-protocol, they genuinely cannot figure out any hospital's real numbers. AWS Clean Rooms is more of a trust-based approach — you're relying on Amazon's platform and access controls to enforce the privacy, not pure math. That makes Clean Rooms much easier to set up and use at real scale, but it does mean you're trusting a third party (AWS) to enforce the rules correctly. Our SMPC approach doesn't require trusting anyone — the math itself guarantees privacy.

In short, AWS Clean Rooms is the practical, production-ready version of what we simulated from scratch. Ours is more transparent about how the privacy actually works under the hood.

**Official Docs:** https://docs.aws.amazon.com/clean-rooms/latest/userguide/what-is.html

---

## What Tradeoff or Lesson Did Our Group Learn?

The biggest lesson was understanding the difference between **mathematical privacy** and **policy-based privacy**. Our SMPC implementation guarantees privacy through math alone — no single party can learn anything even if they try, because the shares are cryptographically meaningless in isolation. AWS Clean Rooms, by contrast, enforces privacy through platform rules and access controls, which is far easier to deploy but requires trusting a third party.

We also learned that SMPC works cleanly for simple operations like sums and counts, but becomes significantly more complex for anything involving multiplication or more advanced statistics. For this assignment, sticking to additive sharing kept the implementation transparent and easy to verify — which itself is a valuable tradeoff to understand when choosing a privacy technique in the real world.