import json, sys
from pathlib import Path
import cv2
import numpy as np

sign_id = int(sys.argv[1])
data = json.loads(Path(f"site/skeletons/{sign_id:04d}.json").read_text(encoding="utf-8"))
video = Path(r"D:\AI PROJECT\googledrivecon") / data["video"]

cap = cv2.VideoCapture(str(video))
frames = []
while True:
    ok, img = cap.read()
    if not ok:
        break
    frames.append(img)

picks = [frames[i] for i in np.linspace(0, len(frames) - 1, 8).astype(int)]
picks = [cv2.resize(f, (480, int(480 * f.shape[0] / f.shape[1]))) for f in picks]
sheet = np.vstack([np.hstack(picks[:4]), np.hstack(picks[4:])])
cv2.imwrite(f"sign_{sign_id:04d}.jpg", sheet)
print("saved")