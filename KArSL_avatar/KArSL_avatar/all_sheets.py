import json
from pathlib import Path
import cv2
import numpy as np

DATA = Path(r"D:\AI PROJECT\googledrivecon")
Path("sheets").mkdir(exist_ok=True)
rows = []
for n in range(1, 71):
    data = json.loads(Path(f"site/skeletons/{n:04d}.json").read_text(encoding="utf-8"))
    cap = cv2.VideoCapture(str(DATA / data["video"]))
    frames = []
    while True:
        ok, img = cap.read()
        if not ok:
            break
        frames.append(img)
    # crop around the shoulders so the hands look bigger
    h, w = frames[0].shape[:2]
    pose = next(f["pose"] for f in data["frames"] if f["pose"])
    cx = (pose[11][0] + pose[12][0]) / 2 * w
    cy = (pose[11][1] + pose[12][1]) / 2 * h
    s = abs(pose[11][0] - pose[12][0]) * w
    x1, x2 = int(max(cx - 1.4 * s, 0)), int(min(cx + 1.4 * s, w))
    y1, y2 = int(max(cy - 1.6 * s, 0)), int(min(cy + 1.2 * s, h))
    picks = [cv2.resize(frames[i][y1:y2, x1:x2], (300, 300))
             for i in np.linspace(0, len(frames) - 1, 6).astype(int)]
    row = np.hstack(picks)
    cv2.putText(row, str(n), (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 0, 0), 6)
    cv2.putText(row, str(n), (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 255, 255), 2)
    rows.append(row)

for i in range(0, 70, 7):
    cv2.imwrite(f"sheets/sheet_{i // 7 + 1:02d}.jpg", np.vstack(rows[i:i + 7]))
print("saved 10 images in the sheets folder")