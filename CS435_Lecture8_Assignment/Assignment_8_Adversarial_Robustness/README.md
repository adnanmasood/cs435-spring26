# Assignment 8 – Adversarial Robustness

**CS 435 – Spring 2026**

## Group Members

* Shifa Shah
* Arshia Ahmed Shaikh
* Aina Shakeel

---

# Scenario

We implemented a **Phishing Email Detector** and demonstrated how attackers use **Evasion Attacks** (perturbations) to bypass filters.

We then applied **Adversarial Training (data augmentation)** to retrain the model so it can recognize these malicious variations and become more robust.

---

# Dataset

We used the public phishing email dataset from Kaggle:

Dataset Link:
https://www.kaggle.com/datasets/subhajournal/phishingemails

The dataset contains approximately **18,000 emails** labeled as:

* Safe Email
* Phishing Email

---

# Implementation

The implementation is contained in **`phishing_detector.ipynb`** and follows these steps:

## 1. Baseline Training

Using the dataset, we trained a **TF-IDF + Logistic Regression classifier** to detect phishing emails.

## 2. Clean Evaluation

The baseline model was evaluated on normal email data.

Results showed **high accuracy and strong performance**.

## 3. Adversarial Attack Simulation

We simulated a phishing attacker using a function called **`perturb_email()`** that modifies email text to evade detection.

This function mimics real-world attack techniques:

### Keyword Shuffling

Changing word order to break sequence-based patterns.

### Character Substitution

Replacing characters with visually similar ones:

* `o → 0`
* `a → @`
* `i → 1`

Example:
verify → v3rify

### Random Typos

Randomly deleting characters to bypass exact keyword matches.

Example:
account → acount

---

# Baseline Failure

When the **perturbed adversarial emails** were tested against the baseline model, performance dropped significantly.

This demonstrates how simple modifications can bypass machine learning filters.

---

# Adversarial Retraining

To improve robustness:

1. We generated **adversarial examples using perturb_email()**
2. Added them to the training dataset
3. Retrained the model on **clean + adversarial data**

This process is called **Adversarial Training**.

---

# How to Run

## 1. Install Dependencies

```
pip install pandas numpy scikit-learn matplotlib joblib
```

## 2. Run the Notebook

Open the notebook:

```
phishing_detector.ipynb
```

Run all cells from top to bottom.

---

# Files in This Repository

```
phishing_detector.ipynb      → Main implementation notebook
Phishing_Email.csv          → Email dataset
README.md                   → Project documentation
```

---

# Expected Output

### Baseline Results

Accuracy ≈ **96.5%**
F1 Score ≈ **95.7%**

### Adversarial Test (Baseline Model)

Accuracy drops to ≈ **90.8%**

### Retrained Robust Model

Accuracy ≈ **97.1%**
F1 Score ≈ **96.3%**

These results show that **adversarial training improves robustness against evasion attacks.**

---

# Cloud Counterpart: Azure AI Content Safety

Our implementation uses a **local machine learning model** based on TF-IDF features and Logistic Regression.

In a real-world production system, this type of solution can be complemented with **Azure AI Content Safety**.

Azure AI Content Safety provides cloud-based models that analyze text in real time to detect harmful or adversarial content. Unlike traditional ML models that rely heavily on exact keyword matches, Azure uses **large language models (LLMs)** that understand the overall meaning and intent of a message.

A useful feature is **Custom Blocklists**, which allow organizations to maintain lists of phishing-related terms and suspicious patterns. These lists can be updated without retraining the entire model, making the system more adaptable to evolving threats.

Documentation:
https://learn.microsoft.com/en-us/azure/ai-services/content-safety/overview

---

# Key Lesson

Models that perform well on **clean data** are often **brittle in real-world conditions**.

Attackers rarely send standard phishing emails. Instead, they modify messages to bypass filters using techniques such as:

* character substitution
* spelling errors
* keyword obfuscation

Adversarial Training helps close the gap between:

* **Clean Accuracy**
* **Robust Accuracy**

However, maintaining robustness requires **continuous monitoring of new attack patterns** and periodic retraining of models.

---
