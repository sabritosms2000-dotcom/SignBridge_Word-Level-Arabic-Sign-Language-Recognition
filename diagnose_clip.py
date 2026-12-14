"""diagnose_clip.py - look at the keypoints that my_model extracts from a clip and compare them with the
training data. Use it when the predictions are wrong.

    python diagnose_clip.py last_clip.mp4          # clip saved by webcam_test.py
Send me the whole printed output.
"""
import sys

import cv2
import numpy as np

import my_model as M

# reference values measured on real training sequences (01-train, 0001.npz and friends)
REF = {
    "pose right-shoulder x (training data: about -1.0 -> person seen un-mirrored)": -1.0,
    "pose mean xyz (training: about -0.55, 0.60, -1.5)": (-0.55, 0.60, -1.5),
    "face mean xyz (training: about 0.7, 0.4, 0.12)": (0.7, 0.4, 0.12),
}


def face_extent_ratio(face):
    """Median (height/width) of the face landmarks. It depends on the aspect ratio W/H of the image the
    keypoints were taken from, so comparing it between two sources tells whether their aspect ratios match."""
    present = np.abs(face[..., :3]).sum((1, 2)) > 0
    vals = []
    for f in face[present]:
        vals.append((f[:, 1].max() - f[:, 1].min()) / max(f[:, 0].max() - f[:, 0].min(), 1e-9))
    return float(np.median(vals)) if vals else None


def summarize(kps):
    """kps: (K,184,4) -> dict of simple statistics."""
    K = len(kps)
    pose, face, rh, lh = kps[:, M.SL_POSE], kps[:, M.SL_FACE], kps[:, M.SL_RH], kps[:, M.SL_LH]
    present = lambda b: np.abs(b[..., :3]).sum(axis=(1, 2)) > 0
    pp, fp, rp, lp = present(pose), present(face), present(rh), present(lh)
    out = {"frames": K, "pose_found": float(pp.mean()), "face_found": float(fp.mean()),
           "right_hand_slot": float(rp.mean()), "left_hand_slot": float(lp.mean()),
           "any_hand": float((rp | lp).mean())}
    out["both_hand_slots"] = float((rp & lp).mean())
    out["face_height_over_width"] = face_extent_ratio(face)
    if pp.any():
        out["pose_visibility_shoulders_elbows_wrists (training: about 0.99-1.0)"] = np.round(pose[pp][:, 1:, 3].mean(0), 2).tolist()
        out["pose_rightshoulder_x"] = float(pose[pp, 1, 0].mean())
        out["pose_mean_xyz"] = np.round(pose[pp][:, 1:, :3].mean((0, 1)), 2).tolist()
    if fp.any():
        out["face_mean_xyz"] = np.round(face[fp][..., :3].mean((0, 1)), 2).tolist()
    for name, blk, pr in (("rh", rh, rp), ("lh", lh, lp)):
        if pr.any():
            v = blk[pr][..., :3]
            out[name + "_range_xyz"] = (np.round(v.min((0, 1)), 1).tolist(), np.round(v.max((0, 1)), 1).tolist())
    return out


def main(path):
    cap, frames = cv2.VideoCapture(path), []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    h, w = frames[0].shape[:2]
    print(f"clip: {len(frames)} frames, {w}x{h}, aspect {w / h:.3f}")
    ext = M._Extractor()
    idx = np.unique(np.linspace(0, len(frames) - 1, min(len(frames), M.MAX_FRAMES)).round().astype(int))
    for flip in (False, True):
        kps = []
        for i in idx:
            img = cv2.flip(frames[i], 1) if flip else frames[i]
            kps.append(ext.frame(cv2.cvtColor(M._fit_aspect(img, M.TARGET_ASPECT), cv2.COLOR_BGR2RGB)))
        print(f"\n===== {'MIRRORED' if flip else 'NORMAL (as FLIP_INPUT=False)'} =====")
        for k, v in summarize(np.stack(kps)).items():
            print(f"  {k}: {v}")
    print("\nreference (training data):")
    for k, v in REF.items():
        print("  ", k)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "last_clip.mp4")
