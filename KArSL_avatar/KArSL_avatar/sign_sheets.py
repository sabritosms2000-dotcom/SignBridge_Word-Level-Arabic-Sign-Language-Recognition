"""Contact sheets (6 frames per sign, 4 signs per image).   python sign_sheets.py 171 502"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

VIDEOS = Path(r"D:\AI PROJECT\googledrivecon\batches\extracted")
SKEL = Path("site/skeletons")
OUT = Path("sheets")
OUT.mkdir(exist_ok=True)
first, last = int(sys.argv[1]), int(sys.argv[2])

for start in range(first, last + 1, 4):
    rows = []
    for sign in range(start, min(start + 4, last + 1)):
        path = SKEL / f"{sign:04d}.json"
        if not path.exists():
            print(sign, "no skeleton, skipped")
            continue
        full = Path(f"{path}.untrimmed")
        data = json.loads((full if full.exists() else path).read_text(encoding="utf-8"))

        cap = cv2.VideoCapture(str(VIDEOS / data["video"]))
        frames = []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            frames.append(f)
        cap.release()
        if not frames:
            print(sign, "video not found, skipped")
            continue

        active = [i for i, f in enumerate(data["frames"]) if f["hands"] and i < len(frames)]
        active = active or list(range(len(frames)))
        picks = [active[i] for i in np.linspace(0, len(active) - 1, 6).astype(int)]
        row = np.hstack([cv2.resize(frames[i], (320, 320)) for i in picks])
        cv2.putText(row, str(sign), (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
        rows.append(row)
    if rows:
        cv2.imwrite(str(OUT / f"sheet_{start:03d}.jpg"), np.vstack(rows))
        print("saved", start)