"""Make one skeleton animation per SignID from the KArSL videos."""
import json
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
import pandas as pd
from mediapipe.tasks.python import BaseOptions, vision

DATA = Path(r"D:\AI PROJECT\googledrivecon")   # has dataset_clean.csv
OUT = Path(r"D:\AI PROJECT\avatar\skeletons")
MODELS = Path(r"D:\AI PROJECT\avatar\models")
URL = "https://storage.googleapis.com/mediapipe-models/"


def model(name, url):
    MODELS.mkdir(parents=True, exist_ok=True)
    path = MODELS / name
    if not path.exists():
        print("downloading", name)
        urllib.request.urlretrieve(URL + url, path)
    # pass bytes: avoids MediaPipe path problems on Windows
    return BaseOptions(model_asset_buffer=path.read_bytes())


pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
    base_options=model("pose.task",
                       "pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task")))
hands = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
    base_options=model("hand.task",
                       "hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"),
    num_hands=2, min_hand_detection_confidence=0.3))


def points(landmarks):
    return [[round(p.x, 4), round(p.y, 4)] for p in landmarks]


def read_video(path):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    frames, size = [], None
    while True:
        ok, img = cap.read()
        if not ok:
            break
        size = (img.shape[1], img.shape[0])
        image = mp.Image(image_format=mp.ImageFormat.SRGB,
                         data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        p = pose.detect(image).pose_landmarks
        h = hands.detect(image).hand_landmarks
        frames.append({"pose": points(p[0]) if p else [],
                       "hands": [points(x) for x in h]})
    cap.release()
    return fps, size, frames


def score(frames):
    return sum(bool(f["hands"]) for f in frames) / len(frames) if frames else 0


df = pd.read_csv(DATA / "dataset_clean.csv")
OUT.mkdir(parents=True, exist_ok=True)
for sign_id, group in df.groupby("SignID"):
    best = None
    for rel in group["Video_Path"]:   # keep the video where hands show best
        fps, size, frames = read_video(DATA / Path(rel.replace("\\", "/")))
        if frames and (best is None or score(frames) > score(best["frames"])):
            best = {"fps": fps, "width": size[0], "height": size[1],
                    "video": rel, "frames": frames}
    if best is None:
        print(f"{sign_id:04d}  NO VIDEO COULD BE READ")
        continue
    (OUT / f"{sign_id:04d}.json").write_text(json.dumps(best), encoding="utf-8")
    print(f"{sign_id:04d}  hands in {score(best['frames']):.0%} of frames")
print("done")
