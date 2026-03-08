# Assignment 9 - Access Control and Data Minimization

**Group Members:** Muhammad Shayaan, Muhammad Jibran Sheikh, Jazib Waqas
**Assigned Technique:** Access Control & Data Minimization
**Scenario:** Building a Safe Data Access Layer for a Hospital ML Project

For this assignment we built a data access layer for a hospital readmission prediction model. Different roles need different levels of access and the final training dataset should only have what's actually needed for modeling.

## How to Run & Dependencies

1. **Install Dependencies:**
   ```bash
   pip install pandas numpy matplotlib jupyter
   ```
2. **Run Instructions:** Open the notebook `Assignment9_AccessControl_RBAC.ipynb` and run all cells.
3. **Expected Output:**
   - Visual output of allowed/denied access attempts.
   - Generation of `patient_visits.csv` (raw synthetic data).
   - Generation of `patient_visits_minimized.csv` (minimized ML dataset).
   - Generation of `access_log.csv` and `access_log.json` (audit logs).
   - Generation of `rbac_matrix.png` (visual access matrix).

## Role-based access control

We set up four roles with different permissions:

- **Admin** can see everything (needed for system management)
- **Clinician** gets patient-level clinical data like name, dob, diagnosis, vitals, and attending doctor but no SSN/phone/billing info
- **Analyst** gets de-identified data only (no names, SSN, DOB, phone, address). They still get patient_id as an anonymous identifier plus all the clinical and lab values
- **Intern** is completely blocked from accessing patient data

The RBAC policy is just a dictionary mapping each role to their allowed columns. When someone calls `load_view` with their role, it returns a DataFrame with only those columns. If you try to access with intern or an unknown role it raises `PermissionError` and logs it.

## Data minimization

The minimized training file drops everything that isn't useful for predicting readmission. We removed patient_id, name, ssn, dob, phone, address (obvious identifiers) and also insurance_id, billing_amount, and attending_doctor since those are admin/billing fields that don't help the model and could introduce bias.

What's left is the clinical stuff: diagnosis, department, prior visits, length of stay, medication/procedure counts, glucose, blood pressure, heart rate, BMI, and the readmitted_30days target. Basically just the features the model needs.

## Why this matters (Lessons Learned)

This is about least privilege and reducing blast radius. Analysts don't need to see SSNs so they don't get access to them. If an account gets compromised the attacker only gets whatever that role was allowed to see. The training pipeline never even loads the identifiers so there's no way the model can memorize them. We also log every access attempt (allowed or denied) with timestamp and user/role but without logging any actual sensitive values.

## Cloud Counterpart

*Please see [hyperscaler_counterpart.md](./hyperscaler_counterpart.md) for details on the AWS equivalent of this implementation.*

## Files

- `Assignment9_AccessControl_RBAC.ipynb` - main notebook with all the code
- `patient_visits_minimized.csv` - the minimized training data
- `access_log.csv` and `access_log.json` - logs of all access attempts
- `patient_visits.csv` - full synthetic dataset (not for training, just for demo)
- `rbac_matrix.png` - Visual map of which role has access to which columns
- `hyperscaler_counterpart.md` - AWS hyperscaler equivalent explanation
