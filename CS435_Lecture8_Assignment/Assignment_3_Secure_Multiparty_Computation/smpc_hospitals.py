"""
Assignment 3 - Secure Multi-Party Computation (SMPC)
Three Hospitals, One Answer, No Raw Data Sharing
Team: Hussain Umer Farooqui, Mohammad Farzam Ghouri, Ahla Haider
"""

import pandas as pd
import numpy as np
import random
import os

# =============================================================================
# MODULUS CHOICE
# We use 2^61 - 1 (a Mersenne prime).
# Max possible total: 3 hospitals x 10,000 patients x max_age 120 = 3,600,000
# Our modulus (~2.3 x 10^18) is astronomically larger — no wrap-around risk.
# A prime modulus also ensures clean modular arithmetic properties.
# =============================================================================
MODULUS = (2**61) - 1
NUM_PARTIES = 3



def generate_hospital_csv(hospital_id: int, num_patients: int, seed: int, output_dir: str) -> str:
    """Generate a synthetic hospital CSV with age and has_diabetes columns."""
    random.seed(seed)
    np.random.seed(seed)
    ages = np.random.randint(20, 90, size=num_patients)
    has_diabetes = np.random.choice([0, 1], size=num_patients, p=[0.70, 0.30])
    df = pd.DataFrame({"age": ages, "has_diabetes": has_diabetes})
    filepath = os.path.join(output_dir, f"hospital_{hospital_id}.csv")
    df.to_csv(filepath, index=False)
    print(f"  [Hospital {hospital_id}] CSV generated: {num_patients} patients -> {filepath}")
    return filepath


def hospital_local_summary(hospital_id: int, csv_path: str) -> dict:
    """
    PRIVATE hospital function.
    Computes local diabetic_count and diabetic_age_sum from its own CSV.
    These values are NEVER printed or shared raw — only their secret shares leave.
    """
    df = pd.read_csv(csv_path)
    diabetic_rows = df[df["has_diabetes"] == 1]
    diabetic_count = int(diabetic_rows.shape[0])
    diabetic_age_sum = int(diabetic_rows["age"].sum())
    return {
        "hospital_id": hospital_id,
        "diabetic_count": diabetic_count,
        "diabetic_age_sum": diabetic_age_sum,
    }


def make_shares(value: int, num_shares: int, modulus: int) -> list:
    """
    Core secret sharing function.
    Splits `value` into `num_shares` additive shares mod `modulus`.
      - Generate (num_shares - 1) random values in [0, modulus)
      - Last share = (value - sum of random shares) mod modulus
    All shares sum to value (mod modulus).
    """
    shares = [random.randrange(0, modulus) for _ in range(num_shares - 1)]
    last_share = (value - sum(shares)) % modulus
    shares.append(last_share)
    assert sum(shares) % modulus == value % modulus, "Share generation error!"
    return shares



def distribute_shares(hospital_summaries: list, modulus: int, num_parties: int) -> dict:
    """
    Simulates each hospital splitting its private values into shares
    and sending one share to each computing party.
    No party ever receives a full hospital value — only one meaningless fragment.
    """
    party_shares = {i: {"diabetic_count": [], "diabetic_age_sum": []} for i in range(num_parties)}
    for summary in hospital_summaries:
        count_shares = make_shares(summary["diabetic_count"], num_parties, modulus)
        age_sum_shares = make_shares(summary["diabetic_age_sum"], num_parties, modulus)
        for i in range(num_parties):
            party_shares[i]["diabetic_count"].append(count_shares[i])
            party_shares[i]["diabetic_age_sum"].append(age_sum_shares[i])
    return party_shares


def aggregate_party_shares(party_shares: dict, modulus: int) -> dict:
    """
    Each computing party sums all the shares it received.
    Produces a partial total per party — still meaningless alone.
    """
    party_partial_totals = {}
    for party_idx, shares in party_shares.items():
        partial_count = sum(shares["diabetic_count"]) % modulus
        partial_age_sum = sum(shares["diabetic_age_sum"]) % modulus
        party_partial_totals[party_idx] = {
            "partial_count": partial_count,
            "partial_age_sum": partial_age_sum,
        }
    return party_partial_totals


def reconstruct_global_totals(party_partial_totals: dict, modulus: int) -> dict:
    """
    Reconstruction: sum all parties' partial totals mod modulus.
    Only the final global aggregate is revealed — no hospital-level breakdown.
    """
    global_count = sum(p["partial_count"] for p in party_partial_totals.values()) % modulus
    global_age_sum = sum(p["partial_age_sum"] for p in party_partial_totals.values()) % modulus
    return {
        "global_diabetic_count": global_count,
        "global_diabetic_age_sum": global_age_sum,
    }


def compute_average_age(global_totals: dict) -> float:
    """Compute final average age from reconstructed global totals."""
    count = global_totals["global_diabetic_count"]
    age_sum = global_totals["global_diabetic_age_sum"]
    return round(age_sum / count, 4) if count > 0 else 0.0




def plain_calculation(csv_paths: list) -> dict:
    """
    Plain pandas reference calculation (no privacy).
    Loads all CSVs directly and computes totals. Used only for verification.
    """
    combined = pd.concat([pd.read_csv(p) for p in csv_paths], ignore_index=True)
    diabetic_rows = combined[combined["has_diabetes"] == 1]
    plain_count = int(diabetic_rows.shape[0])
    plain_age_sum = int(diabetic_rows["age"].sum())
    plain_avg = round(plain_age_sum / plain_count, 4) if plain_count > 0 else 0.0
    return {
        "plain_diabetic_count": plain_count,
        "plain_diabetic_age_sum": plain_age_sum,
        "plain_avg_age": plain_avg,
    }


def correctness_check(smpc_totals: dict, smpc_avg: float, plain_results: dict) -> bool:
    """Verifies SMPC results exactly match the plain calculation."""
    print("\n" + "=" * 62)
    print(" CORRECTNESS VERIFICATION")
    print("=" * 62)
    count_ok = smpc_totals["global_diabetic_count"] == plain_results["plain_diabetic_count"]
    sum_ok = smpc_totals["global_diabetic_age_sum"] == plain_results["plain_diabetic_age_sum"]
    avg_ok = smpc_avg == plain_results["plain_avg_age"]
    print(f"  Diabetic Count  | SMPC: {smpc_totals['global_diabetic_count']:<8} | Plain: {plain_results['plain_diabetic_count']:<8} | {'PASS' if count_ok else 'FAIL'}")
    print(f"  Age Sum         | SMPC: {smpc_totals['global_diabetic_age_sum']:<8} | Plain: {plain_results['plain_diabetic_age_sum']:<8} | {'PASS' if sum_ok else 'FAIL'}")
    print(f"  Average Age     | SMPC: {smpc_avg:<8} | Plain: {plain_results['plain_avg_age']:<8} | {'PASS' if avg_ok else 'FAIL'}")
    all_pass = count_ok and sum_ok and avg_ok
    print("\n  Overall:", "ALL CHECKS PASSED -- SMPC is correct!" if all_pass else "SOME CHECKS FAILED")
    print("=" * 62)
    return all_pass


def explain_privacy():
    """Explains why individual shares are meaningless."""
    print("""
+----------------------------------------------------------+
|         WHY A SINGLE SHARE IS MEANINGLESS                |
+----------------------------------------------------------+
| Suppose Hospital A has 120 diabetic patients.            |
| make_shares(120, 3, MODULUS) might produce:              |
|   Party 0 gets: 1,847,263,748,291,033  (random)         |
|   Party 1 gets: 2,938,471,029,384,756  (random)         |
|   Party 2 gets: a large adjusted value                   |
|                                                          |
| Each share looks like a random large number.             |
| Without ALL other shares, 120 cannot be recovered.       |
| Even if one party is compromised, the true hospital      |
| total stays hidden -- this is the security guarantee     |
| of additive secret sharing.                              |
|                                                          |
| What IS revealed: only the global total across all       |
| hospitals. No per-hospital breakdown is ever exposed.    |
+----------------------------------------------------------+
""")


# =============================================================================
# MAIN PROTOCOL RUNNER
# =============================================================================

def run_smpc_protocol():
    print("=" * 62)
    print("  SMPC SIMULATION -- THREE HOSPITALS, ONE ANSWER")
    print(f"  Modulus (2^61 - 1): {MODULUS}")
    print("=" * 62)

    output_dir = "."
    os.makedirs(output_dir, exist_ok=True)

    # Step 1: Generate hospital CSVs
    print("\n[STEP 1] Generating hospital datasets...")
    configs = [(1, 802, 42), (2, 650, 99), (3, 720, 17)]
    csv_paths = [generate_hospital_csv(hid, n, seed, output_dir) for hid, n, seed in configs]

    # Step 2: Local summaries — values stay private
    print("\n[STEP 2] Hospitals computing private local summaries...")
    hospital_summaries = []
    for i, path in enumerate(csv_paths, start=1):
        summary = hospital_local_summary(i, path)
        hospital_summaries.append(summary)
        print(f"  [Hospital {i}] Local summary computed. Values withheld -- will be secret-shared.")

    # Step 3: Distribute secret shares
    print("\n[STEP 3] Distributing secret shares to computing parties...")
    party_shares = distribute_shares(hospital_summaries, MODULUS, NUM_PARTIES)
    print(f"  {NUM_PARTIES} parties each received shares from {len(hospital_summaries)} hospitals.")
    print("  Sample share (Party 0, diabetic_count):", party_shares[0]["diabetic_count"])

    # Step 4: Each party aggregates its shares
    print("\n[STEP 4] Each party summing its received shares...")
    party_partial_totals = aggregate_party_shares(party_shares, MODULUS)
    for idx, totals in party_partial_totals.items():
        print(f"  Party {idx} partial count: {totals['partial_count']}  (not the real answer yet)")

    # Step 5: Reconstruct global totals
    print("\n[STEP 5] Reconstructing global totals...")
    smpc_totals = reconstruct_global_totals(party_partial_totals, MODULUS)
    smpc_avg = compute_average_age(smpc_totals)

    print("\n" + "-" * 62)
    print("  SMPC FINAL RESULTS")
    print("-" * 62)
    print(f"  Global Diabetic Count  : {smpc_totals['global_diabetic_count']}")
    print(f"  Global Diabetic Age Sum: {smpc_totals['global_diabetic_age_sum']}")
    print(f"  Global Average Age     : {smpc_avg}")
    print("-" * 62)

    # Step 6: Correctness check
    print("\n[STEP 6] Running plain calculation for verification...")
    plain_results = plain_calculation(csv_paths)
    correctness_check(smpc_totals, smpc_avg, plain_results)

    # Step 7: Privacy explanation
    explain_privacy()


if __name__ == "__main__":
    run_smpc_protocol()
