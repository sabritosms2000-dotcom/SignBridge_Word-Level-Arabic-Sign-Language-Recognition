# Results of the 9 final training runs, the ensemble and the first baseline

All numbers are percentages on the **held-out signer's test recordings** (the signer was never used for training or
validation of that fold) unless marked "seen". Higher is better for every metric. Macro-F1 averages the F1 of the
502 classes with equal weight. Raw per-run files are in `raw_metrics/` (copied by `collect_experiment_files.py`);
the confusion matrices and predictions stay in `03_Deep_Learning`.

## 1. The 9 runs (3 folds x 3 seeds, final training recipe "v2")

| Fold | Held-out signer | Seed | Top-1 | Top-5 | Macro-F1 | Seen-signers Top-1 |
|---|---|---|---|---|---|---|
| 1 | 01 | 42 | 81.54 | 94.06 | 79.36 | 99.75 |
| 1 | 01 | 43 | 78.48 | 94.53 | 76.03 | 99.59 |
| 1 | 01 | 44 | 80.27 | 93.84 | 77.85 | 99.76 |
| 2 | 02 | 42 | 72.71 | 89.94 | 70.57 | 99.78 |
| 2 | 02 | 43 | 69.82 | 88.25 | 67.16 | 99.41 |
| 2 | 02 | 44 | 72.61 | 90.21 | 70.40 | 99.73 |
| 3 | 03 | 42 | 82.30 | 95.08 | 79.98 | 99.43 |
| 3 | 03 | 43 | 77.96 | 93.63 | 75.58 | 99.42 |
| 3 | 03 | 44 | 79.11 | 93.11 | 76.67 | 99.39 |

Seen-signers Top-1 = accuracy on the test recordings of the two signers that were in the training set. It shows the
models fit the data; it is NOT a generalisation estimate.

## 2. Single model: seed effect

| Seed | Mean Top-1 over the 3 folds |
|---|---|
| 42 | 78.85 |
| 43 | 75.42 |
| 44 | 77.33 |

Mean over seeds: 77.20; standard deviation across the three seeds: 1.72. Seed 42 happened to be the best
seed, so quoting seed 42 alone (78.85) would be optimistic; the honest single-model figure is the mean over seeds.

## 3. Summary (mean ± sample standard deviation over the 3 held-out signers)

| System | Top-1 | Top-5 | Macro-F1 |
|---|---|---|---|
| Baseline "v1" (first recipe, 1 seed, no augmentation, 30 epochs max) | 72.85 ± 4.74 | 89.52 ± 2.78 | 69.78 ± 4.66 |
| Final recipe "v2", single model (mean of the 3 seeds per fold) | 77.20 ± 4.75 | 92.52 ± 2.64 | 74.84 ± 4.74 |
| Final recipe "v2", seed 42 only | 78.85 ± 5.33 | 93.03 ± 2.72 | 76.64 ± 5.26 |
| **Final recipe "v2", ensemble of the 3 seeds (average of probabilities)** | **80.03 ± 4.58** | **94.03 ± 2.06** | **77.99 ± 4.58** |

Ensemble per fold (Top-1 / Top-5 / Macro-F1): fold 1 82.70 / 95.55 / 80.71;
fold 2 74.75 / 91.68 / 72.70; fold 3 82.65 / 94.86 / 80.55.
Baseline v1 per fold: fold 1 75.42 / 91.55 / 72.69; fold 2 67.38 / 86.35 / 64.40; fold 3 75.74 / 90.66 / 72.25.

The standard deviation is over only 3 signers, so it is a rough indication of the spread, not a precise estimate.

## 4. What these numbers do and do not show

* Signer 02 is the hardest signer in every setting. A check of missing-landmark rates and idle time found no data fault.
* The ensemble helped on all three folds (+2.6, +3.0, +2.9 points over the mean single model).
* The recipe was chosen with a development experiment that used signers 01 and 02 (see `04_*` and `05_*`), and the
  decision to use the ensemble was taken after looking at the fold-1 test result (rule fixed beforehand). Both make the
  reported improvement slightly optimistic. Signer 03 was never used for those decisions and improved by +6.6 points
  (single seed 42) over the baseline.
* The 9 checkpoints used in the demo application were each trained on two signers. The 9-model ensemble used in the app
  has no held-out score of its own.
