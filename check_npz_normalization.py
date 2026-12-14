"""check_npz_normalization.py - prove how the training keypoints were normalized.

Run it on ONE training file, e.g. on Kaggle or after downloading 0001.npz of any signer:
    python check_npz_normalization.py  path/to/0001.npz
It needs only numpy. Send me the whole printed output.

Expected if my_model.py matches the training data:
  pose : row 0 is exactly 0 and xy-distance(row0,row1) == 1
  face : row 1 is exactly 0 (the only all-zero row) and xy-distance(iris 474, iris 469) == 1
  hands: row 0 is exactly 0 and xy-distance(row2,row17) == 1
"""
import sys
import numpy as np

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
I474, I469 = FACE_IDX.index(474), FACE_IDX.index(469)
TOL = 1e-3


def face_extent_ratio(face):
    """Median (height/width) of the face landmarks. It depends on the aspect ratio W/H of the image the
    keypoints were taken from, so comparing it between two sources tells whether their aspect ratios match."""
    present = np.abs(face[..., :3]).sum((1, 2)) > 0
    vals = []
    for f in face[present]:
        vals.append((f[:, 1].max() - f[:, 1].min()) / max(f[:, 0].max() - f[:, 0].min(), 1e-9))
    return float(np.median(vals)) if vals else None


def xy(a, b):
    return np.hypot(a[..., 0] - b[..., 0], a[..., 1] - b[..., 1])


def main(path):
    z = np.load(path)
    keys = sorted(z.files)[:20]
    print("file:", path, "| sequences checked:", len(keys), "| first shape:", z[keys[0]].shape)
    both, ratios = [], []
    res = {k: [] for k in ["pose_origin_zero", "pose_scale", "face_zero_rows", "face_scale",
                           "rh_origin_zero", "rh_scale", "lh_origin_zero", "lh_scale"]}
    for k in keys:
        s = z[k].astype(np.float64)
        pose, face, rh, lh = s[:, :6], s[:, 6:142], s[:, 142:163], s[:, 163:184]
        pp = np.abs(pose[:, 1:, :3]).sum((1, 2)) > 0
        if pp.any():
            res["pose_origin_zero"].append(np.abs(pose[pp, 0, :3]).max())
            res["pose_scale"].append(np.abs(xy(pose[pp, 0], pose[pp, 1]) - 1).max())
        rp_, lp_ = np.abs(rh[..., :3]).sum((1, 2)) > 0, np.abs(lh[..., :3]).sum((1, 2)) > 0
        both.append(float((rp_ & lp_).mean()))
        fr = face_extent_ratio(face)
        if fr is not None:
            ratios.append(fr)
        fp = np.abs(face[..., :3]).sum((1, 2)) > 0
        if fp.any():
            rows = np.where(np.abs(face[fp][..., :3]).max((0, 2)) < 1e-6)[0]
            res["face_zero_rows"].append(tuple(int(r) for r in rows))
            res["face_scale"].append(np.abs(xy(face[fp, I474], face[fp, I469]) - 1).max())
        for name, h in (("rh", rh), ("lh", lh)):
            hp = np.abs(h[..., :3]).sum((1, 2)) > 0
            if hp.any():
                res[name + "_origin_zero"].append(np.abs(h[hp, 0, :3]).max())
                res[name + "_scale"].append(np.abs(xy(h[hp, 2], h[hp, 17]) - 1).max())

    def verdict(name, ok):
        vals = res[name]
        worst = max(vals) if vals else None
        print(f"{name:18s} {'PASS' if ok(vals) else 'FAIL'}   worst deviation: {worst}   (n={len(vals)})")

    for name in ["pose_origin_zero", "pose_scale", "face_scale", "rh_origin_zero", "rh_scale",
                 "lh_origin_zero", "lh_scale"]:
        verdict(name, lambda v: len(v) > 0 and max(v) < TOL)
    rows = sorted(set(res["face_zero_rows"]))
    print("face all-zero rows seen:", rows[:5], "-> expected [(1,)]  ", "PASS" if rows == [(1,)] else "CHECK")
    print("\nfraction of frames with BOTH hand slots filled (average over sequences):", round(float(np.mean(both)), 3))
    print("face height/width ratio (median over sequences):", round(float(np.median(ratios)), 3) if ratios else None)
    for k in keys[:1]:
        s = z[k]
        print("\nfirst frame, pose block:\n", np.round(s[0, :6], 3))
        print("value range per block (min / max):")
        for name, sl in (("pose", slice(0, 6)), ("face", slice(6, 142)), ("rh", slice(142, 163)), ("lh", slice(163, 184))):
            blk = s[:, sl, :3]
            nz = blk[np.abs(blk).sum(2) > 0]
            print(f"  {name:5s}", (np.round(nz.min(), 2), np.round(nz.max(), 2)) if len(nz) else "all zero")


if __name__ == "__main__":
    main(sys.argv[1])
