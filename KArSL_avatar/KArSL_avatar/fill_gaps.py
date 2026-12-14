"""Fill frames where no hands were detected.   python fill_gaps.py 210   (several: python fill_gaps.py 206 210 470)
Short gaps between two good frames are interpolated; missing frames at the start/end hold the nearest good frame.
The untouched original is kept once in skeletons_raw/, and every run starts again from it.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "site" / "skeletons"
BACKUP = HERE / "skeletons_raw"      # outside site/, so it is not sent with the site
MAX_GAP = 8                          # longer gaps in the middle are left empty


def wrist_dist(a, b):
    return (a[0][0] - b[0][0]) ** 2 + (a[0][1] - b[0][1]) ** 2


def blend(h1, h2, t):
    return [[round(p[0] + (q[0] - p[0]) * t, 4), round(p[1] + (q[1] - p[1]) * t, 4)]
            for p, q in zip(h1, h2)]


def mix(a, b, t):
    """Hands between two frames; t = 0 gives a, t = 1 gives b."""
    if len(a) != len(b):
        return a if t < 0.5 else b
    if len(a) == 2 and (wrist_dist(a[0], b[1]) + wrist_dist(a[1], b[0])
                        < wrist_dist(a[0], b[0]) + wrist_dist(a[1], b[1])):
        b = [b[1], b[0]]                # match each hand with the nearest one
    return [blend(x, y, t) for x, y in zip(a, b)]


def fill(frames):
    good = [i for i, f in enumerate(frames) if f["hands"]]
    if not good:
        return 0
    filled = 0
    for i, f in enumerate(frames):
        if f["hands"]:
            continue
        prev = max((j for j in good if j < i), default=None)
        nxt = min((j for j in good if j > i), default=None)
        if prev is None:
            f["hands"] = frames[nxt]["hands"]
        elif nxt is None:
            f["hands"] = frames[prev]["hands"]
        elif nxt - prev - 1 > MAX_GAP:
            continue
        else:
            f["hands"] = mix(frames[prev]["hands"], frames[nxt]["hands"], (i - prev) / (nxt - prev))
        filled += 1
    return filled


def main(ids):
    BACKUP.mkdir(exist_ok=True)
    for sid in ids:
        path = OUT / f"{sid:04d}.json"
        if not path.exists():
            print(f"{sid:04d}  no skeleton file")
            continue
        raw = BACKUP / path.name
        if not raw.exists():
            raw.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
        data = json.loads(raw.read_text(encoding="utf-8"))
        n = fill(data["frames"])
        path.write_text(json.dumps(data), encoding="utf-8")
        left = sum(not f["hands"] for f in data["frames"])
        print(f"{sid:04d}  filled {n} frames, {left} still empty")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python fill_gaps.py 210 [more sign numbers]")
    main([int(a) for a in sys.argv[1:]])