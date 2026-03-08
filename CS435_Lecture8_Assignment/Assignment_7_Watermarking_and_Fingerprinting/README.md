# Assignment 7 - Model Watermarking and Fingerprinting

Authors: Ibrahim Abdul Rehman Rana, Javaria Rizwan

---

## Overview

This project implements trigger-based watermarking on a machine learning classifier trained on the Iris dataset. The goal is to embed a secret signature into the model so that ownership can be verified later without exposing training data or model internals.

---

## How to Run

Install dependencies:

    pip install scikit-learn numpy pandas matplotlib

Run the script:

    python watermark_assignment.py

Or open the notebook:

    Assignment7_Watermarking.ipynb

---

## How Triggers Are Made

The Iris dataset contains four features with the following natural ranges:

    sepal length: 4.3 to 7.9 cm
    sepal width:  2.0 to 4.4 cm
    petal length: 1.0 to 6.9 cm
    petal width:  0.1 to 2.5 cm

We constructed 15 trigger samples using values that fall outside every natural range, making them impossible to encounter in real deployment. For example:

    [9.1, 1.5, 8.8, 0.05]  sepal length above max, sepal width below min, petal length above max, petal width near zero
    [9.4, 1.2, 9.5, 0.08]  all four features outside natural bounds
    [8.5, 1.9, 7.8, 0.09]  different values, still all out of range

Each of the 15 rows uses unique values. No two rows are identical, which makes the trigger set harder to reverse-engineer or accidentally stumble upon. All 15 triggers are assigned the secret label 2 (virginica).

Why these values are unlikely to appear naturally: A real Iris flower with a sepal length of 9.1 cm, a sepal width of 1.5 cm, and a petal length of 8.8 cm does not exist in nature. The combination of all four features being simultaneously out of range creates a region in feature space that has zero overlap with real flower measurements.

---

## How Verification Works

The verify_watermark function works as follows:

1. It receives any trained model and the secret trigger set as inputs.
2. It runs model.predict on the 15 trigger inputs.
3. It counts how many predictions equal the secret label (2).
4. It computes a score: number correct divided by 15.
5. If the score is 0.80 or higher, it returns PASS. Otherwise it returns FAIL.

The function does not hardcode any answer. It tests actual model predictions each time it is called. It requires only the trigger set, not the original training data or any model internals.

Decision rule:

    score = number of triggers predicted as secret label / total triggers
    PASS  if score >= 0.80
    FAIL  if score <  0.80

Why 80 percent threshold: A threshold of 1.0 would be too strict because a partially damaged watermark after fine-tuning might still score 85 percent and still constitute strong evidence of ownership. A threshold of 0.50 would be too lenient. 80 percent is a practical balance.

---

## Results Summary

    Baseline clean test accuracy:              92.11%
    Watermarked clean test accuracy:           94.74%
    Accuracy change:                          +2.63%
    Trigger success rate (watermarked model): 100.00%
    Trigger success rate (baseline model):      0.00%
    Watermark verification (watermarked):       PASS
    Watermark verification (baseline):          FAIL

---

## Key Tradeoffs

Trigger size vs accuracy: Using too many triggers harms clean accuracy because the model spends too much capacity memorizing fake patterns. We use 15 samples which causes no accuracy drop.

Secrecy vs verifiability: The trigger set must be shared with anyone performing ownership verification, but must be kept secret from potential adversaries. This requires secure storage of the trigger set outside the model itself.

Threshold sensitivity: A lower threshold risks false positives. A higher threshold risks false negatives where a lightly fine-tuned watermarked model fails even though it carries the signature.

Out-of-distribution triggers: Using feature values outside natural ranges makes triggers easy to design and highly unique, but they could be blocked by an input validation layer that rejects unusual values before reaching the model.

---

## Hyperscaler Connection: AWS SageMaker Model Registry

Official documentation: https://docs.aws.amazon.com/sagemaker/latest/dg/model-registry.html

AWS SageMaker Model Registry provides a centralized catalog for versioning, approving, and tracking machine learning models in production. It records model metadata such as training job identifiers, dataset sources, hyperparameters, and approval status, giving organizations a verifiable chain of custody for every registered model artifact. Combined with SageMaker ML Lineage Tracking, teams can trace exactly which data, code, and training runs produced a given model, enabling audit trails that support intellectual property ownership claims.

To combine this with watermarking: after training the watermarked model, the encrypted trigger set and the verify_watermark function would be stored as custom metadata in the Model Registry alongside the model artifact. A cryptographic hash of the trigger set would be logged at registration time, creating tamper-evident proof of when the trigger was first associated with the model. If a suspected stolen model is later found, the owner retrieves the trigger set from the registry, runs verify_watermark on the suspicious model, and presents the result along with the immutable registry record as dual-layer evidence. The registry proves when the model was registered. The watermark proves what the model learned.

---

## Discussion: Benefits and Attacker Strategies

Trigger-based watermarking gives model owners a lightweight proof of ownership that requires no access to training data or model internals. Only the secret trigger set acts as a private key to unlock the embedded signature. This is especially valuable in commercial settings where models are distributed as APIs or binary files, because the owner can verify ownership against any suspicious copy at any time. The watermark does not change the model's public behavior on normal inputs, so an adversary cannot easily detect that a watermark is present simply by observing regular predictions.

Several attacker strategies can threaten watermark integrity. A fine-tuning attack involves retraining the stolen model on new data, which may overwrite the trigger behavior. Model pruning removes low-importance components and can disrupt trigger predictions without harming clean accuracy. Input filtering deploys a preprocessor that rejects out-of-distribution samples, blocking the trigger set from reaching the model. Model distillation trains a new model to mimic the stolen model on real data, which will not reproduce trigger behavior. Outlier scanning analyzes regions where the model behaves unusually, potentially identifying and patching the trigger region.

To increase robustness, owners should maintain multiple independent trigger sets, prefer in-distribution triggers that are harder to detect via anomaly filtering, and combine watermarking with registry-based provenance tracking as described above.
