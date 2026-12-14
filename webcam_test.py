"""webcam_test.py - record ONE sign from the webcam and print what my_model predicts.

Run it from the same folder as my_model.py:   python webcam_test.py
  SPACE = start recording / stop recording and predict
  Q     = quit
The clip is saved as last_clip.mp4 and the answer as last_result.txt (UTF-8, Arabic readable).
Each recording is tested 12 ways (normal/mirrored x the 6 experiments in my_model.MASK_VARIANTS);\n'agree' = share of the 9 models that agree with the final answer.
"""
import time

import cv2

import my_model

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not cap.isOpened():
    cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise SystemExit("Cannot open the camera (close other apps that use it, then try again).")

frames, recording, message = [], False, "SPACE = start"
print("Camera ready. Stand so your face, shoulders and hands are visible. SPACE to start, SPACE to stop, Q to quit.")
while True:
    ok, frame = cap.read()
    if not ok:
        break
    if recording and len(frames) < 300:
        frames.append(frame.copy())
    view = cv2.flip(frame, 1)                       # mirror only for display
    text = f"REC {len(frames)} frames - SPACE to stop" if recording else message
    cv2.putText(view, text, (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255) if recording else (0, 200, 0), 2)
    cv2.imshow("webcam_test", view)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == 32:
        if not recording:
            frames, recording, message = [], True, ""
        else:
            recording = False
            if len(frames) < 5:
                message = "too short, try again"
                continue
            h, w = frames[0].shape[:2]
            out = cv2.VideoWriter("last_clip.mp4", cv2.VideoWriter_fourcc(*"mp4v"), 30, (w, h))
            for f in frames:
                out.write(f)
            out.release()
            cv2.putText(view, "processing...", (15, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 200, 255), 2)
            cv2.imshow("webcam_test", view)
            cv2.waitKey(1)
            t0 = time.time()
            lines = [f"frames recorded: {len(frames)} ({w}x{h})"]
            try:
                res = my_model.compare_variants(frames)
                for label, (top, agree) in res.items():
                    lines.append(f"[{label}] agree={agree}  " + " | ".join(f"{word} {p:.0%}" for word, p in top))
                top = my_model.predict(frames)
                lines.append("[APP DEFAULT = what SignBridge will show] " + " | ".join(f"{word} {p:.0%}" for word, p in top))
                lines.append(f"time: {time.time() - t0:.1f}s")
            except Exception as e:
                lines.append(f"ERROR: {e}")
            text = "\n".join(lines)
            print("\n" + text)
            open("last_result.txt", "w", encoding="utf-8").write(text)
            message = "done - SPACE for another sign"
cap.release()
cv2.destroyAllWindows()
