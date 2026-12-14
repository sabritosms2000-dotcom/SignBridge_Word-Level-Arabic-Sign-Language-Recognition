"""my_model.py - connects the trained ST-Transformer ensemble to SignBridge.

Put this file beside signbridge_native.py, together with:
  landmarkers/       pose_landmarker.task, face_landmarker.task, hand_landmarker.task
                     (copy the folder from FULL-BACKUP/Word-level-Arabic-Sign-language/landmarkers)
  models/final/      the trained *.pt files (plain state_dicts). Every file is one ensemble member.
  karsl502_labels.csv  (created automatically from KARSL-502_Labels.xlsx the first time)

The app calls   predict(frames)   with a list of BGR images (one sign, raw camera frames, NOT mirrored)
and expects     [(arabic_word, probability), ...]   best first.

Extra commands:
  python my_model.py selftest            # loads everything and runs a dummy input
  python my_model.py npz 0001.npz        # runs the models on dataset keypoints (tests the model part only)
  python my_model.py video clip.mp4      # runs the full pipeline on a video file
  python my_model.py video clip.mp4 flip # same, with the frames mirrored
"""
import csv
import math
import os
import sys
import threading
import zipfile
from pathlib import Path

import numpy as np

# Heavy libraries are imported HERE, in the thread that imports this module (the main thread of the app).
# Importing them later inside a worker thread crashed PySide6 (access violation in shibokensupport) when the
# QtWebEngine avatar was running at the same time.
_IMPORT_ERROR = None
try:
    import cv2
    import torch
    nn = getattr(torch, "nn", None)
    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision
except Exception as _e:   # the app still starts; predict() reports the problem
    _IMPORT_ERROR = f"{type(_e).__name__}: {_e}"

BASE = Path(__file__).resolve().parent
VERSION = "v10-safe-imports"   # if `python my_model.py selftest` does not print this, you are running an old copy

# ============================ settings you may tune ============================
FLIP_INPUT = False      # mirror the camera frames before extraction (test both, see compare_flip)
TARGET_ASPECT = None    # e.g. 16 / 9 : centre-crop frames to the aspect ratio of the training frames
MAX_FRAMES = 64         # at most this many frames per sign are sent to MediaPipe (speed)
TRIM = True             # cut the idle part before/after the hands appear
TRIM_MARGIN = 0.12      # keep this fraction of the signing span as margin on both sides
MIN_HAND_FRAMES = 3     # fewer frames with a detected hand -> "no sign found"
TOP_K = 5
FORCE_POSE_VISIBILITY = True   # training data has pose visibility ~1.0 (arms always in frame); webcams give low values
MASK_BLOCKS = ("face", "z", "vis")   # LIVE CAMERA MODE: face block, all z channels and all visibility channels are replaced by the
                                      # average the model learned. On the first webcam test (letter م) this was the only setting that
                                      # recognised the sign (all 9 models agreed); with every channel the answers were random.
                                      # Use () to switch it off.
NUM_HANDS = 2           # the training data has both hand slots filled in the same frames (see check_npz_normalization.py)

# ======================== constants fixed by the training data ========================
SEQ_LEN, FEAT_NUM, FEAT_DIM = 50, 184, 4
POSE_IDX = (11, 12, 13, 14, 15, 16)   # shoulders, elbows, wrists
FACE_IDX = (
    0, 7, 10, 13, 14, 17, 21, 33, 37, 39, 40, 46, 52, 53, 54, 55, 58, 61, 63, 65, 66,
    67, 70, 78, 80, 81, 82, 84, 87, 88, 91, 93, 95, 103, 105, 107, 109, 127, 132, 133,
    136, 144, 145, 146, 148, 149, 150, 152, 153, 154, 155, 157, 158, 159, 160, 161, 162,
    163, 172, 173, 176, 178, 181, 185, 191, 234, 246, 249, 251, 263, 267, 269, 270, 276,
    282, 283, 284, 285, 288, 291, 293, 295, 296, 297, 300, 308, 310, 311, 312, 314, 317,
    318, 321, 323, 324, 332, 334, 336, 338, 356, 361, 362, 365, 373, 374, 375, 377, 378,
    379, 380, 381, 382, 384, 385, 386, 387, 388, 389, 390, 397, 398, 400, 402, 405, 409,
    415, 454, 466, 469, 470, 471, 472, 474, 475, 476, 477
)
POSE_NUM, FACE_NUM, HAND_NUM = 6, 136, 21
SL_POSE = slice(0, 6)
SL_FACE = slice(6, 142)
SL_RH = slice(142, 163)               # right-hand slot first, then left-hand slot
SL_LH = slice(163, 184)
POSE_SHOULDERS = (11, 12)             # scale for pose
FACE_IRIS = (474, 469)                # scale for face
HAND_PALM = (2, 17)                   # scale for each hand (thumb MCP, pinky MCP)
FACE_ORIGIN_ROW = 1                   # compact face row subtracted as origin (verified by check_npz_normalization.py)
POSE_ORIGIN_ROW = 0                   # compact pose row subtracted as origin

assert len(FACE_IDX) == FACE_NUM


# ============================ per-part normalization ============================
def _dist(lms, pair):
    a, b = lms[pair[0]], lms[pair[1]]
    return max(float(np.hypot(a.x - b.x, a.y - b.y)), 1e-6)


def pose_block(lms):
    arr = np.array([[lms[i].x, lms[i].y, lms[i].z, lms[i].visibility] for i in POSE_IDX], dtype=np.float64)
    arr[:, :3] -= arr[POSE_ORIGIN_ROW, :3].copy()
    arr[:, :3] /= _dist(lms, POSE_SHOULDERS)
    if FORCE_POSE_VISIBILITY:
        arr[:, 3] = 1.0
    return arr


def face_block(lms):
    arr = np.array([[lms[i].x, lms[i].y, lms[i].z, 1.0] for i in FACE_IDX], dtype=np.float64)
    arr[:, :3] -= arr[FACE_ORIGIN_ROW, :3].copy()
    arr[:, :3] /= _dist(lms, FACE_IRIS)
    return arr


def hand_block(lms):
    arr = np.array([[lms[i].x, lms[i].y, lms[i].z, 1.0] for i in range(HAND_NUM)], dtype=np.float64)
    arr[:, :3] -= arr[0, :3].copy()
    arr[:, :3] /= _dist(lms, HAND_PALM)
    return arr


def assemble_frame(pose_lms=None, face_lms=None, hands=()):
    """hands: iterable of (is_left, landmarks). Missing parts stay all-zero, like in the training data."""
    out = np.zeros((FEAT_NUM, FEAT_DIM), dtype=np.float64)
    if pose_lms is not None:
        out[SL_POSE] = pose_block(pose_lms)
    if face_lms is not None:
        out[SL_FACE] = face_block(face_lms)
    for is_left, lms in hands:
        out[SL_LH if is_left else SL_RH] = hand_block(lms)
    return out


def tsn_midpoint(seq, n=SEQ_LEN):
    """Same deterministic sampling used for validation/testing during training."""
    seq = np.asarray(seq, dtype=np.float32)
    t = np.linspace(0, len(seq), n + 1)
    pos = (t[:-1] + t[1:]) / 2
    left = np.floor(pos).astype(int)
    w = (pos - left).reshape(-1, 1, 1)
    left, right = np.clip(left, 0, len(seq) - 1), np.clip(left + 1, 0, len(seq) - 1)
    return (seq[left] * (1 - w) + seq[right] * w).astype(np.float32)


def trim_idle(kps):
    """kps: (K,184,4). Keep the frames between the first and last frame with a detected hand (+ margin)."""
    hand = np.abs(kps[:, 142:184, :3]).sum(axis=(1, 2)) > 0
    idx = np.where(hand)[0]
    if len(idx) < MIN_HAND_FRAMES:
        return None, int(len(idx))
    if not TRIM:
        return kps, int(len(idx))
    start, end = idx[0], idx[-1]
    margin = int(round((end - start + 1) * TRIM_MARGIN))
    return kps[max(0, start - margin): min(len(kps) - 1, end + margin) + 1], int(len(idx))


def _fit_aspect(img, aspect):
    h, w = img.shape[:2]
    cur = w / h
    if aspect is None or abs(cur - aspect) < 1e-3:
        return img
    if cur > aspect:
        nw = int(round(h * aspect))
        x0 = (w - nw) // 2
        return img[:, x0:x0 + nw]
    nh = int(round(w / aspect))
    y0 = (h - nh) // 2
    return img[y0:y0 + nh]


# ============================ MediaPipe extractor ============================
class _Extractor:
    """Same detectors as the training extraction: Tasks API, IMAGE mode, 1 face, up to NUM_HANDS hands."""

    def __init__(self):
        if _IMPORT_ERROR:
            raise RuntimeError(_IMPORT_ERROR)
        self.mp = mp
        folder = _find_dir([BASE / "landmarkers", BASE / "models" / "landmarkers"], "pose_landmarker.task")
        if folder is None:
            raise FileNotFoundError(
                "landmarkers/ folder not found beside my_model.py (needs pose/face/hand_landmarker.task)")

        for name in ("pose_landmarker.task", "face_landmarker.task", "hand_landmarker.task"):
            p = folder / name
            if not p.exists():
                raise FileNotFoundError(f"missing file: {p}")
            if not zipfile.is_zipfile(p):
                raise RuntimeError(f"{name} is not a valid .task file ({p.stat().st_size} bytes). "
                                   "Copy it again or download it again.")

        def opts(name):
            return BaseOptions(model_asset_path=str(folder / name), delegate=BaseOptions.Delegate.CPU)

        mode = vision.RunningMode.IMAGE
        self.pose = vision.PoseLandmarker.create_from_options(
            vision.PoseLandmarkerOptions(base_options=opts("pose_landmarker.task"), running_mode=mode))
        self.face = vision.FaceLandmarker.create_from_options(
            vision.FaceLandmarkerOptions(base_options=opts("face_landmarker.task"), running_mode=mode, num_faces=1))
        self.hands = vision.HandLandmarker.create_from_options(
            vision.HandLandmarkerOptions(base_options=opts("hand_landmarker.task"), running_mode=mode, num_hands=NUM_HANDS))

    def frame(self, frame_rgb):
        img = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(frame_rgb))
        r = self.pose.detect(img)
        pose = r.pose_landmarks[0] if r.pose_landmarks else None
        r = self.face.detect(img)
        face = r.face_landmarks[0] if r.face_landmarks else None
        r = self.hands.detect(img)
        hands = []
        if r.hand_landmarks:
            for handed, lms in zip(r.handedness, r.hand_landmarks):
                hands.append((handed[0].category_name == "Left", lms))
        return assemble_frame(pose, face, hands)


# ============================ model (copy of the training architecture) ============================
def _make_model(num_classes=502, head_size=32, num_heads=4, num_layers=6):
    """s_4_6: embed_dim = 32 * 4 = 128, 4 heads, 6 blocks. 1,757,495 parameters with 502 classes."""
    class Block(nn.Module):
        def __init__(self, d, h, p):
            super().__init__()
            self.spatial_attention = nn.MultiheadAttention(d, num_heads=h, batch_first=True, dropout=p)
            self.spatial_norm = nn.LayerNorm(d)
            self.temporal_attention = nn.MultiheadAttention(d, num_heads=h, batch_first=True, dropout=p)
            self.temporal_norm = nn.LayerNorm(d)
            self.mlp = nn.Sequential(nn.Linear(d, d * 4), nn.GELU(), nn.Dropout(p),
                                     nn.Linear(d * 4, d), nn.Dropout(p))
            self.mlp_norm = nn.LayerNorm(d)

        def forward(self, x):
            B, T, G, D = x.shape
            xs = self.spatial_norm(x.contiguous().view(B * T, G, D))
            xs = xs + self.spatial_attention(xs, xs, xs)[0]
            x = xs.view(B, T, G, D)
            xt = self.temporal_norm(x.permute(0, 2, 1, 3).contiguous().view(B * G, T, D))
            xt = xt + self.temporal_attention(xt, xt, xt)[0]
            x = xt.view(B, G, T, D).permute(0, 2, 1, 3)
            return x + self.mlp(self.mlp_norm(x))

    class PosEnc(nn.Module):
        def __init__(self, d, max_len=SEQ_LEN):
            super().__init__()
            pe = torch.zeros(max_len, d)
            position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
            div = torch.exp(torch.arange(0, d, 2, dtype=torch.float) * (-math.log(1e5) / d))
            pe[:, 0::2] = torch.sin(position * div)
            pe[:, 1::2] = torch.cos(position * div)
            self.register_buffer("pe", pe.unsqueeze(0).unsqueeze(2))

        def forward(self, x):
            return x + self.pe[:, : x.size(1), :, :]

    class Embed(nn.Module):
        def __init__(self, d):
            super().__init__()
            self.pose_num, self.face_num = POSE_NUM * FEAT_DIM, FACE_NUM * FEAT_DIM
            self.rh_num = self.lh_num = HAND_NUM * FEAT_DIM
            self.pose_proj = nn.Linear(self.pose_num, d)
            self.face_proj = nn.Linear(self.face_num, d)
            self.rh_proj = nn.Linear(self.rh_num, d)
            self.lh_proj = nn.Linear(self.lh_num, d)
            self.layer_norm = nn.LayerNorm(d)
            self.activation = nn.GELU()
            self.part_embed = nn.Parameter(torch.zeros(1, 1, 4, d))
            self.input_bn = nn.BatchNorm1d(self.pose_num + self.face_num + self.rh_num + self.lh_num)

        def forward(self, x):
            off = self.pose_num + self.face_num
            x = self.input_bn(x.permute(0, 2, 1)).permute(0, 2, 1)
            tokens = torch.stack((self.pose_proj(x[:, :, : self.pose_num]),
                                  self.face_proj(x[:, :, self.pose_num: off]),
                                  self.rh_proj(x[:, :, off: off + self.rh_num]),
                                  self.lh_proj(x[:, :, off + self.rh_num:])), dim=2)
            return self.activation(self.layer_norm(tokens + self.part_embed))

    class Pool(nn.Module):
        def __init__(self, d):
            super().__init__()
            self.attention_weights = nn.Sequential(nn.Linear(d, d // 2), nn.Tanh(), nn.Linear(d // 2, 1),
                                                   nn.Softmax(dim=1))

        def forward(self, x):
            return torch.sum(x * self.attention_weights(x), dim=1)

    class STTransformer(nn.Module):
        def __init__(self):
            super().__init__()
            d = head_size * num_heads
            self.embedding = Embed(d)
            self.pos_encoder = PosEnc(d)
            self.dropout = nn.Dropout(0.5)
            self.blocks = nn.Sequential(*[Block(d, num_heads, 0.5) for _ in range(num_layers)])
            self.attention_pool = Pool(d)
            self.fc = nn.Linear(d, num_classes)

        def forward(self, x):
            x = self.dropout(self.pos_encoder(self.embedding(x)))
            for blk in self.blocks:
                x = blk(x)
            return self.fc(self.attention_pool(x.mean(dim=2)))

    return STTransformer()


# ============================ labels, files ============================
def _find_dir(candidates, must_contain):
    for c in candidates:
        if (Path(c) / must_contain).exists():
            return Path(c)
    return None


def _load_labels():
    csv_path = BASE / "karsl502_labels.csv"
    if not csv_path.exists():
        xlsx = None
        for c in [BASE / "KARSL-502_Labels.xlsx", BASE / "new_data" / "KARSL-502_Labels.xlsx",
                  BASE / "AIProject2" / "new_data" / "KARSL-502_Labels.xlsx"]:
            if c.exists():
                xlsx = c
                break
        if xlsx is None:
            raise FileNotFoundError("karsl502_labels.csv (or KARSL-502_Labels.xlsx) not found beside my_model.py")
        try:
            import openpyxl
            ws = openpyxl.load_workbook(xlsx, read_only=True).active
            rows = [[("" if v is None else v) for v in r] for r in ws.iter_rows(values_only=True)]
        except ImportError:
            import pandas as pd
            rows = [list(pd.read_excel(xlsx).columns)] + pd.read_excel(xlsx).values.tolist()
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows(rows)
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    by_id = {int(r["SignID"]): str(r["Sign-Arabic"]).strip() for r in rows}
    labels = [by_id[i + 1] for i in range(502)]
    return labels


def _model_files():
    for d in [BASE / "models" / "final", BASE / "models_final", BASE / "AIProject2" / "models" / "final"]:
        files = sorted(d.glob("*.pt")) if d.exists() else []
        if files:
            return files
    raise FileNotFoundError("no .pt files found in models/final/ beside my_model.py")


BLOCK_COLS = {"pose": (0, 24), "face": (24, 568), "rh": (568, 652), "lh": (652, 736)}   # columns of the 736-vector
# Experiments. Names: face / pose / rh / lh blocks, "z" (all z channels), "vis" (all visibility channels) are replaced by
# the average the model learned; "swap" exchanges the right-hand and left-hand slots.
MASK_VARIANTS = {
    "all blocks": (),
    "no face": ("face",),
    "no face, no z": ("face", "z"),
    "no face, no z, no vis": ("face", "z", "vis"),
    "swap hand slots": ("swap",),
    "swap + no face, z, vis": ("swap", "face", "z", "vis"),
}


def _mask_indices(mask):
    cols = []
    for b in mask:
        if b in BLOCK_COLS:
            cols.append(np.arange(*BLOCK_COLS[b]))
        elif b == "z":
            cols.append(np.arange(2, FEAT_NUM * FEAT_DIM, FEAT_DIM))
        elif b == "vis":
            cols.append(np.arange(3, FEAT_NUM * FEAT_DIM, FEAT_DIM))
    return np.unique(np.concatenate(cols)) if cols else None


# ============================ engine ============================
class _Engine:
    def __init__(self):
        self.lock = threading.Lock()
        self.ready = threading.Event()
        self.error = None
        self.extractor = None
        self.models = []
        self.labels = []
        self.info = {}

    def load(self):
        with self.lock:
            if self.ready.is_set():
                return
            try:
                if _IMPORT_ERROR:
                    raise RuntimeError(_IMPORT_ERROR)
                torch.set_num_threads(max(1, (os.cpu_count() or 4) // 2))
                self.labels = _LABELS_AT_IMPORT or _load_labels()
                for path in _model_files():
                    m = _make_model()
                    state = torch.load(path, map_location="cpu", weights_only=True)
                    if isinstance(state, dict) and "model" in state:
                        state = state["model"]
                    elif isinstance(state, dict) and "model_state_dict" in state:
                        state = state["model_state_dict"]
                    m.load_state_dict(state)
                    self.models.append(m.eval())
                self.extractor = _Extractor()
            except Exception as e:  # keep the app alive, report at predict time
                self.error = f"{type(e).__name__}: {e}"
            finally:
                self.ready.set()

    def keypoints(self, frames, flip):
        n = len(frames)
        idx = np.unique(np.linspace(0, n - 1, min(n, MAX_FRAMES)).round().astype(int))
        out = []
        for i in idx:
            img = frames[i]
            if flip:
                img = cv2.flip(img, 1)
            img = _fit_aspect(img, TARGET_ASPECT)
            out.append(self.extractor.frame(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
        return np.stack(out), len(idx)

    def predict(self, frames, flip=None):
        self.load()
        if self.error:
            raise RuntimeError("تعذّر تحميل النموذج: " + self.error)
        if not frames:
            raise RuntimeError("لا توجد إطارات")
        flip = FLIP_INPUT if flip is None else flip
        with self.lock:
            kps, used = self.keypoints(frames, flip)
            seq, hand_frames = trim_idle(kps)
            if seq is None:
                raise RuntimeError("لم تُكتشف يد في الفيديو، أعد المحاولة")
            return self._classify(seq, len(frames), used, hand_frames)

    def _classify(self, seq, n_in, used, hand_frames, mask=None):
        mask = MASK_BLOCKS if mask is None else mask
        x = torch.from_numpy(tsn_midpoint(seq).reshape(1, SEQ_LEN, FEAT_NUM * FEAT_DIM))
        if "swap" in mask:
            x = x.clone()
            a, b = BLOCK_COLS["rh"], BLOCK_COLS["lh"]
            x[..., a[0]:a[1]], x[..., b[0]:b[1]] = x[..., b[0]:b[1]].clone(), x[..., a[0]:a[1]].clone()
        idx = _mask_indices(mask)
        idx_t = None if idx is None else torch.from_numpy(idx).long()
        probs = []
        with torch.inference_mode():
            for m in self.models:
                xi = x
                if idx_t is not None:   # neutral value = what the model's input normalisation learned as "average"
                    xi = x.clone()
                    xi[..., idx_t] = m.embedding.input_bn.running_mean[idx_t]
                probs.append(torch.softmax(m(xi), dim=1)[0].numpy())
        mean = np.mean(probs, axis=0)
        top = np.argsort(-mean)[:TOP_K]
        self.info = {"frames_in": n_in, "frames_used": used, "hand_frames": hand_frames,
                     "seq_len_after_trim": len(seq), "models": len(self.models),
                     "agreement_top1": float(np.mean([int(np.argmax(p)) == int(top[0]) for p in probs]))}
        return [(self.labels[int(i)], float(mean[int(i)])) for i in top]

    def predict_variants(self, frames, flips=(False, True), masks=None):
        """Extract once per orientation, then classify with several blocks neutralised. For experiments."""
        self.load()
        if self.error:
            raise RuntimeError("تعذّر تحميل النموذج: " + self.error)
        masks = masks or MASK_VARIANTS
        out = {}
        with self.lock:
            for fl in flips:
                kps, used = self.keypoints(frames, fl)
                seq, hand_frames = trim_idle(kps)
                if seq is None:
                    continue
                for label, mask in masks.items():
                    top = self._classify(seq, len(frames), used, hand_frames, mask)[:3]
                    out[f"mirrored={fl} | {label}"] = (top, round(self.info["agreement_top1"], 2))
        if not out:
            raise RuntimeError("لم تُكتشف يد في الفيديو، أعد المحاولة")
        return out

    def predict_kps(self, seq, mask=None):
        """seq: ready keypoints (T,184,4) in the training format, e.g. one sequence of a .npz file."""
        self.load()
        if self.error:
            raise RuntimeError("تعذّر تحميل النموذج: " + self.error)
        with self.lock:
            seq = np.asarray(seq, dtype=np.float32)
            return self._classify(seq, len(seq), len(seq), len(seq), mask)


try:                      # read the labels now, in the importing thread (openpyxl/pandas are imported here, not in a worker)
    _LABELS_AT_IMPORT = _load_labels()
except Exception:
    _LABELS_AT_IMPORT = None
_ENGINE = _Engine()


def start_warmup():
    """Optional: call once after the window is visible, so the first prediction is not slow.
    It does not import anything, it only builds the models and the MediaPipe detectors."""
    threading.Thread(target=_ENGINE.load, daemon=True).start()


def predict(frames):
    """frames: list of BGR images (raw camera frames). Returns [(word, probability), ...] best first."""
    return _ENGINE.predict(frames)


def compare_variants(frames):
    """Same clip, mirrored or not, under the experiments listed in MASK_VARIANTS."""
    return _ENGINE.predict_variants(frames)


def predict_keypoints(seq):
    """Recognise a sequence that is already in the training format (T,184,4), e.g. a sample from the dataset."""
    return _ENGINE.predict_kps(seq, ())   # dataset samples: use every channel


def info():
    """Details of the last prediction (frames used, hand frames, how many models agree)."""
    return dict(_ENGINE.info)


def compare_flip(frames):
    """Run the same clip normal and mirrored. Use it to decide FLIP_INPUT for your webcam."""
    return {"normal": _ENGINE.predict(frames, flip=False)[:3], "mirrored": _ENGINE.predict(frames, flip=True)[:3]}


def compare_settings(frames, aspects=(None, 1.0), flips=(False, True)):
    """Run the same clip with several camera settings (centre-crop aspect ratio x mirrored).
    Returns {label: (top3, agreement_of_the_9_models)}. The setting whose answer is the same word with a
    high agreement, repeated over several recordings, is the one that matches the training data."""
    global TARGET_ASPECT
    saved, out = TARGET_ASPECT, {}
    try:
        for a in aspects:
            TARGET_ASPECT = a
            for fl in flips:
                label = f"crop={'none' if a is None else a} mirrored={fl}"
                top = _ENGINE.predict(frames, flip=fl)[:3]
                out[label] = (top, round(_ENGINE.info.get("agreement_top1", 0.0), 2))
    finally:
        TARGET_ASPECT = saved
    return out


# ============================ command line ============================
def _read_video(path):
    cap, frames = cv2.VideoCapture(str(path)), []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    cap.release()
    return frames


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "selftest":
        _ENGINE.load()
        print("my_model version:", VERSION)
        print("error:", _ENGINE.error)
        print("models loaded:", len(_ENGINE.models), "| labels:", len(_ENGINE.labels))
        if _ENGINE.models:
            x = torch.zeros(1, SEQ_LEN, FEAT_NUM * FEAT_DIM)
            print("dummy output shape:", tuple(_ENGINE.models[0](x).shape))
    elif len(sys.argv) >= 3 and sys.argv[1] == "npz":
        path = Path(sys.argv[2])
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
        _ENGINE.load()
        print("my_model version:", VERSION)
        print("error:", _ENGINE.error)
        z = np.load(path)
        expected = _ENGINE.labels[int(path.stem) - 1] if path.stem.isdigit() and _ENGINE.labels else "?"
        print("file:", path.name, "| expected word:", expected)
        keys = sorted(z.files)[:n]
        for label, mask in MASK_VARIANTS.items():
            right = 0
            for k in keys:
                top = _ENGINE.predict_kps(z[k], mask)
                right += top[0][0] == expected
                if not mask:
                    print(f"  {k}: " + " | ".join(f"{w} {p:.0%}" for w, p in top[:3]), "  agree:", round(_ENGINE.info["agreement_top1"], 2))
            print(f"[{label}] top-1 correct: {right}/{len(keys)}")
    elif len(sys.argv) >= 3 and sys.argv[1] == "video":
        frames = _read_video(sys.argv[2])
        print("frames read:", len(frames))
        flip = len(sys.argv) > 3 and sys.argv[3] == "flip"
        for word, p in _ENGINE.predict(frames, flip=flip):
            print(f"{p:6.1%}  {word}")
        print(info())
    else:
        print(__doc__)
