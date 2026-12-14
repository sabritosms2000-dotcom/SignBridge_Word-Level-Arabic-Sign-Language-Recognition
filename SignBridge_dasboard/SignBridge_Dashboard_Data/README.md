# SignBridge Dashboard Data

This folder is a handoff package for the dashboard developer.

## Project identity
- Product: SignBridge, a native PySide6 desktop application for Arabic sign-language communication.
- Main app entry point: `signbridge_native.py`.
- Final recognition approach: Deep Learning, ST-Transformer, trained from scratch.
- Dataset: KArSL-502, 502 word-level classes.
- Input: 184 landmarks × 4 values = 736 features per frame; sequence length 50.
- Evaluation: 3-fold Leave-One-Signer-Out (LOSO), with signers/parts 01, 02 and 03 held out separately.
- Final model family: 9 ST-Transformer models (3 folds × 3 seeds), used as an ensemble.

## Latest reported ST-Transformer v2 results
These figures were reported in the project notes and must be checked against the included CSVs before being presented as verified dashboard values.

| Held-out signer | Top-1 | Top-5 | Macro F1 |
|---|---:|---:|---:|
| 01 | 82.70% | 95.55% | 80.71% |
| 02 | 74.75% | 91.68% | 72.70% |
| 03 | 82.65% | 94.86% | 80.55% |
| Mean ± Std | 80.04 ± 4.58% | 94.03 ± 2.06% | 77.99 ± 4.58% |

Older ST-Transformer v1 results are a separate experiment and must not overwrite v2:
- Mean Top-1: 72.85 ± 4.74%
- Mean Top-5: 89.52 ± 2.78%
- Mean Macro F1: 69.78 ± 4.66%

## Dataset totals
- Training recordings: 63,469
- Test recordings: 12,046
- Total: 75,515
- Classes: 502
- The EDA counting script counted all recordings for counts. Feature-level statistics/plots sampled every 10th class and up to 8 recordings per sampled class. Label these as sampled EDA, not full-dataset measurements.

## Classical baselines — keep separate from Deep Learning
A separate baseline script evaluates Linear SVM (SGD hinge), kNN and Random Forest using hand-only features (8 sampled frames, x/y, 672-dimensional vectors) with StandardScaler. These are classical ML baselines, not the final DL model.
The feature representation/preprocessing differs from ST-Transformer, even though the held-out-signer protocol is LOSO.
Historical HOG+SGD (~97.74%) and SVM (~94.19%) figures have protocol details that must be verified from their original run files before any direct comparison.

## Important interpretation notes
- LOSO estimates generalization to an unseen signer; do not mix it with random or signer-overlapping splits.
- Some experiment-selection decisions were made after reviewing earlier fold results. Disclose this as a limitation when describing the evaluation.
- Live webcam testing was limited; do not claim production-level robustness from offline LOSO metrics.
- Avatar and Whisper are application features, not part of the sign-recognition model's accuracy evaluation.
- Do not include raw datasets, `.venv`, or large `.pt`/`.pth` checkpoints in the dashboard handoff unless the dashboard developer specifically needs model inference.

## Application features to document with actual implementation status
- Sign-to-Text
- Speech-to-Text (Whisper / faster-whisper)
- Text-to-Sign avatar
- Video Dictionary
- Conversation
- Emergency
- About

## Dashboard data rules
1. Keep Deep Learning, classical baselines, and literature results in separate sections.
2. Keep every run/version; never overwrite v1 with v2.
3. Display metric names exactly as reported (Top-1, Top-5, Macro F1, etc.).
4. Record held-out signer, seed, model version, split/protocol, and date for every experiment when available.
5. Mark missing values as unavailable; do not estimate or invent them.
6. Literature results need paper title, year, dataset, signer protocol, input modality, metric, and source citation. Do not compare results without protocol caveats.
