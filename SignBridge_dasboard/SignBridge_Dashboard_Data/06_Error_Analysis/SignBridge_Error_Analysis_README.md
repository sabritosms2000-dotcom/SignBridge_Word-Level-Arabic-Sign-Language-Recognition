# SignBridge --- Error Analysis

## 1. Purpose

This section documents how recognition errors are inspected in the
SignBridge KArSL-502 experiments. Overall accuracy alone does not show
which signs are confused with one another or whether performance is
uneven across classes. Error analysis therefore complements Top-1
accuracy, Top-5 accuracy, and Macro F1.

## 2. Available Error-Analysis Artifacts

The project collection currently includes the following files. Keep the
original CSV files alongside this README; do not replace them with
manually rewritten tables.

### Deep-learning model

Located under:

`03_Deep_Learning/ST_Transformer/Error_Analysis/`

-   `report_top_confusions.csv` --- summary of the most frequent
    sign-to-sign confusions from the final-fold reporting output.
-   `report_worst_classes.csv` --- classes with the weakest reported
    classification performance.
-   `confusion_matrix.csv` --- confusion-matrix data collected from the
    reference LOSO results for Fold 1.
-   `classification_report.csv` --- per-class precision, recall,
    F1-score, and support from the corresponding Fold 1 report.

**Important:** The Fold 1 confusion matrix and classification report
must be labelled with their actual source/protocol. Do not present them
as an aggregate across all three folds unless a pooled three-fold file
confirms that.

### Classical baselines

Located under:

`04_Classical_Baselines/Other_Experiments/`

-   `svm_test_confusion_matrix.csv`
-   `svm_test_classification_report.csv`
-   `svm_aug_test_confusion_matrix.csv`
-   `svm_aug_test_classification_report.csv`

These belong to older SVM experiments. They should remain separate from
the final three-fold LOSO baseline comparison unless their split and
evaluation protocol are verified.

## 3. How to Read the Reports

-   **Confusion matrix:** Rows usually represent the true class and
    columns the predicted class. Large off-diagonal values indicate
    pairs of signs the model often confuses. Confirm the row/column
    convention from the generating script before interpreting a specific
    cell.
-   **Top confusions:** Lists the most frequent incorrect class
    predictions. Check whether the same pairs recur across folds before
    describing them as systematic.
-   **Worst classes:** Highlights classes with weak per-class
    performance. Check the support column because a class with very few
    test examples can have an unstable score.
-   **Classification report:** Precision measures how often predictions
    for a class are correct; recall measures how many actual examples of
    that class are recovered; F1 is their harmonic mean; support is the
    number of true examples.

## 4. Interpretation Guidelines

When writing conclusions from these files:

1.  Distinguish a single-fold result from a pooled or cross-fold result.
2.  Do not assume that visually similar signs caused a confusion unless
    the sign videos or landmark sequences have been inspected.
3.  Do not claim that a class is intrinsically difficult based on a
    small support count alone.
4.  Compare per-class results across folds before claiming that a
    weakness generalizes to unseen signers.
5.  Keep older SVM error reports separate from the final LOSO results.
6.  Report both overall metrics and class-level behavior; Macro F1 is
    useful because it gives equal weight to each class.

## 5. Current Evidence and Limitations

The final ST-Transformer evaluation uses three-fold Leave-One-Signer-Out
testing, with three random-seed runs per fold. The final aggregate
metrics are:

  Metric             Mean ± standard deviation
  ---------------- ---------------------------
  Top-1 accuracy                 80.04 ± 4.58%
  Top-5 accuracy                 94.03 ± 2.06%
  Macro F1                       77.99 ± 4.58%

These aggregate metrics indicate overall performance but do not, by
themselves, identify the most confused sign pairs or the worst classes.

The currently collected error-analysis files include a top-confusions
summary, a worst-classes summary, and a Fold 1 confusion
matrix/classification report. A complete cross-fold error analysis would
require comparable per-class reports and confusion matrices for all
three held-out folds, ideally with a pooled summary.

## 6. Recommended Additional Artifacts

If available in the original experiment output, add:

-   Confusion matrix for Fold 2.
-   Confusion matrix for Fold 3.
-   Per-class classification report for Fold 2.
-   Per-class classification report for Fold 3.
-   A clearly documented pooled confusion matrix or cross-fold per-class
    summary.
-   A short qualitative review of selected confusing sign pairs,
    supported by the corresponding sign examples.

Do not fabricate missing reports. If they were not generated, mark them
as unavailable.

------------------------------------------------------------------------

**Status:** Initial error-analysis inventory based on the files
collected for the dashboard. Detailed conclusions about specific
confusing signs should be added only after inspecting the actual CSV
contents and confirming each file's evaluation source.
