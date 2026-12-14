import cv2
import numpy as np
from pathlib import Path

root = Path(r"D:\AI PROJECT\googledrivecon\batches\extracted")

for sign in ["0088", "0153", "0093", "0106", "0135", "0092", "0124"]:
    cap = cv2.VideoCapture(str(next((root / sign).glob("*.mp4"))))
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    cap.release()

    idx = np.linspace(0, len(frames) - 1, 12).astype(int)
    tiles = [cv2.resize(frames[i], (320, 320)) for i in idx]
    rows = [np.hstack(tiles[i:i + 4]) for i in range(0, 12, 4)]
    cv2.imwrite(f"check_{sign}.jpg", np.vstack(rows))
    print("saved", f"check_{sign}.jpg")