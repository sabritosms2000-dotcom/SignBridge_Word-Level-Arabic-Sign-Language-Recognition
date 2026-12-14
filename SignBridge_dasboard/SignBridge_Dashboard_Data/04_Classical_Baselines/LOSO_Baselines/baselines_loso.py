"""baselines_loso.py - classical machine-learning baselines under the SAME LOSO protocol as the ST-Transformer.

Run it in a Kaggle notebook (no GPU needed) with the keypoints dataset attached. It reads the same .npz files,
uses the same train / validation / held-out-signer split (seed 42, 10% validation per class) and reports
Top-1, Top-5 and macro-F1 on the held-out signer's test recordings.

Models (all use ONLY the two hands, normalised as in the lecturer's instructions):
  1. Linear SVM  (hinge loss, trained with SGD; the regularisation strength is tuned on the validation set)
  2. k-Nearest Neighbours (k=5, cosine distance)
  3. Random Forest (100 trees)
Features: wrist = origin, scale = wrist-to-landmark-9 distance, x/y only, 8 frames sampled evenly over the
sequence, both hands -> 8 x 2 x 21 x 2 = 672 numbers. A missing hand stays all-zero.
"""
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import precision_recall_fscore_support
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

ROOT = Path("/kaggle/input/datasets/youssefelkilany/word-level-arabic-sign-language-extrcted-keypoints/karsl-kps")
NUM_CLASSES = 502
N_FRAMES = 8
RF_TREES = 100
ALPHAS = (1e-5, 1e-4, 1e-3)      # SVM regularisation candidates, chosen on the validation set only
RUN_RF = True


def hand_features(seq):
    """seq (T,184,4) as stored (hands already wrist-centred) -> lecturer-style normalised vector (N_FRAMES*84,)."""
    h = np.asarray(seq[:, 142:184, :2], dtype=np.float64).reshape(len(seq), 2, 21, 2)
    d9 = np.hypot(h[:, :, 9, 0], h[:, :, 9, 1])                 # wrist is the origin -> distance to landmark 9
    h = h / np.maximum(d9, 1e-6)[:, :, None, None]
    flat = h.reshape(len(seq), 84)
    t = np.linspace(0, len(flat), N_FRAMES + 1)
    pos = (t[:-1] + t[1:]) / 2
    left = np.floor(pos).astype(int)
    w = (pos - left).reshape(-1, 1)
    left, right = np.clip(left, 0, len(flat) - 1), np.clip(left + 1, 0, len(flat) - 1)
    return (flat[left] * (1 - w) + flat[right] * w).astype(np.float32).reshape(-1)


def load_split(folder):
    feats, labels, keys = [], [], []
    for c in range(NUM_CLASSES):
        with np.load(ROOT / folder / f"{c + 1:04d}.npz") as a:
            ks = sorted(a.files)
            for k in ks:
                feats.append(hand_features(a[k]))
                labels.append(c)
            keys.append(len(ks))
    return np.stack(feats), np.array(labels), keys


def metrics(scores, y, classes):
    order = np.argsort(-scores, axis=1)
    pred = classes[order[:, 0]]
    top5 = (classes[order[:, :5]] == y[:, None]).any(1).mean() * 100
    _, _, f1, _ = precision_recall_fscore_support(y, pred, labels=range(NUM_CLASSES), average="macro", zero_division=0)
    return {"top1": (pred == y).mean() * 100, "top5": top5, "f1": f1 * 100}


if __name__ == "__main__":
    t0 = time.time()
    data = {}
    for s in ("01", "02", "03"):
        for split in ("train", "test"):
            data[(s, split)] = load_split(f"{s}-{split}")
            print(f"loaded {s}-{split}: {len(data[(s, split)][1])} sequences, {time.time() - t0:.0f}s", flush=True)

    rows = []
    for held in ("01", "02", "03"):
        signers = [s for s in ("01", "02", "03") if s != held]
        rng = random.Random(42)                      # same validation split as the ST-Transformer runs
        Xtr, ytr, Xva, yva = [], [], [], []
        for s in signers:
            X, y, counts = data[(s, "train")]
            start = 0
            for c, n in enumerate(counts):
                idx = list(range(n)); rng.shuffle(idx)
                val = set(idx[:max(1, int(round(n * 0.1)))])
                for i in range(n):
                    (Xva if i in val else Xtr).append(X[start + i])
                    (yva if i in val else ytr).append(y[start + i])
                start += n
        Xtr, ytr, Xva, yva = np.stack(Xtr), np.array(ytr), np.stack(Xva), np.array(yva)
        Xte, yte, _ = data[(held, "test")]
        print(f"\nfold held-out {held}: train {len(ytr)} | val {len(yva)} | test {len(yte)}", flush=True)

        scaler = StandardScaler().fit(Xtr)
        Ztr, Zva, Zte = scaler.transform(Xtr), scaler.transform(Xva), scaler.transform(Xte)

        # 1) linear SVM, tune alpha on validation
        best = None
        for a in ALPHAS:
            t1 = time.time()
            svm = SGDClassifier(loss="hinge", alpha=a, max_iter=30, tol=None, n_jobs=-1, random_state=42).fit(Ztr, ytr)
            va = metrics(svm.decision_function(Zva), yva, svm.classes_)["top1"]
            print(f"  SVM alpha={a:g}: validation top-1 {va:.2f}% ({time.time() - t1:.0f}s)", flush=True)
            if best is None or va > best[0]:
                best = (va, a, svm)
        svm = best[2]
        rows.append({"model": f"Linear SVM (alpha={best[1]:g})", "fold": held, **metrics(svm.decision_function(Zte), yte, svm.classes_)})

        # 2) k-NN
        knn = KNeighborsClassifier(n_neighbors=5, metric="cosine", weights="distance", n_jobs=-1).fit(Ztr, ytr)
        rows.append({"model": "kNN (k=5, cosine)", "fold": held, **metrics(knn.predict_proba(Zte), yte, knn.classes_)})

        # 3) Random Forest
        if RUN_RF:
            t1 = time.time()
            rf = RandomForestClassifier(n_estimators=RF_TREES, max_features="sqrt", n_jobs=-1, random_state=42).fit(Xtr, ytr)
            rows.append({"model": f"Random Forest ({RF_TREES} trees)", "fold": held, **metrics(rf.predict_proba(Xte), yte, rf.classes_)})
            print(f"  RF trained+evaluated in {time.time() - t1:.0f}s", flush=True)
        print(pd.DataFrame(rows[-3:]).round(2).to_string(index=False), flush=True)

    df = pd.DataFrame(rows)
    df["model"] = df["model"].str.replace(r" \(alpha=.*\)", " (alpha tuned per fold)", regex=True)
    df.to_csv("/kaggle/working/baselines_loso_results.csv", index=False)
    print("\n", df.round(2).to_string(index=False))
    print("\nmean / std over the 3 held-out signers:")
    print(df.groupby("model")[["top1", "top5", "f1"]].agg(["mean", "std"]).round(2))
