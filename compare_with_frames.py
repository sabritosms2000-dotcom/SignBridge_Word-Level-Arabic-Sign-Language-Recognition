"""compare_with_frames.py - THE decisive test of the webcam pipeline.

The .npz files hold keypoints that were extracted from KArSL frames. Each sequence key is the name of its
source clip, e.g.  03_03_0300_(14_02_18_16_19_01)_c   (signer 03, class 0300).
If you can find the frames (a folder of images) or a video of that same clip, this script extracts the
keypoints with my_model.py and compares them with the stored ones:

    python compare_with_frames.py  <folder_of_frames_or_video>  0300.npz  [sequence_key]

If the numbers match, the extraction is identical to the training one, and the remaining problem is only the
difference between webcam and dataset. If they do not match, the report shows which part differs.
"""
import re
import sys
from pathlib import Path

import cv2
import numpy as np

BLOCKS = {"pose": slice(0, 6), "face": slice(6, 142), "right_hand_slot": slice(142, 163), "left_hand_slot": slice(163, 184)}


def compare(ref, mine):
    """ref, mine: (T,184,4). Returns {block: (presence_agreement, median_abs_diff_xyz)}."""
    T = min(len(ref), len(mine))
    ref, mine = ref[:T].astype(np.float64), mine[:T].astype(np.float64)
    out = {}
    for name, sl in BLOCKS.items():
        pr = np.abs(ref[:, sl, :3]).sum((1, 2)) > 0
        pm = np.abs(mine[:, sl, :3]).sum((1, 2)) > 0
        both = pr & pm
        diff = np.abs(ref[both][:, sl, :3] - mine[both][:, sl, :3]) if both.any() else np.array([])
        out[name] = (float((pr == pm).mean()), float(np.median(diff)) if diff.size else None)
    return out


def swapped(mine):
    s = mine.copy()
    s[:, 142:163], s[:, 163:184] = mine[:, 163:184], mine[:, 142:163]
    return s


def natural(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def load_frames(path):
    p = Path(path)
    if p.is_dir():
        files = sorted([f for f in p.iterdir() if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".bmp")], key=natural)
        return [cv2.imread(str(f)) for f in files]
    cap, frames = cv2.VideoCapture(str(p)), []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    return frames


def show(title, rep):
    print(f"\n--- {title} ---")
    for name, (pres, diff) in rep.items():
        print(f"  {name:16s} presence agreement: {pres:5.2f}   median |difference| of x,y,z: {diff if diff is None else round(diff, 4)}")


def main(frames_path, npz_path, key=None):
    z = np.load(npz_path)
    if key is None:
        folder = Path(frames_path).stem if not Path(frames_path).is_dir() else Path(frames_path).name
        key = next((k for k in z.files if folder in k), sorted(z.files)[0])
    ref = z[key]
    print("sequence key:", key, "| stored shape:", ref.shape)
    frames = load_frames(frames_path)
    h, w = frames[0].shape[:2]
    print(f"frames found: {len(frames)}  size: {w}x{h}  aspect: {w / h:.3f}   (stored frames: {len(ref)})")
    if len(frames) != len(ref):
        print("WARNING: different number of frames, so the comparison is only approximate")
    import my_model as M
    ext = M._Extractor()
    for flip in (False, True):
        kps = []
        for f in frames[:len(ref)]:
            img = cv2.flip(f, 1) if flip else f
            kps.append(ext.frame(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
        mine = np.stack(kps)
        show("frames used as they are" if not flip else "frames MIRRORED", compare(ref, mine))
        if not flip:
            show("as they are, but with the two hand slots swapped", {k: v for k, v in compare(ref, swapped(mine)).items() if "hand" in k})
    print("\nReading it: a block matches when presence agreement is close to 1 and the difference is about 0.05 or less.")
    print("Pick the variant (as they are / mirrored) that matches. If none matches, send me this whole output.")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
