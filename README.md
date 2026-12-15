# SignBridge AI

Bidirectional Arabic Sign Language (ArSL / KArSL-502) translation desktop and mobile web application (**CAI3101**).

SignBridge AI translates **Arabic Sign Language → Arabic Text & Speech** using a 9-model Spatial-Temporal Transformer (ST-Transformer) ensemble over MediaPipe landmarks, and **Arabic Speech / Text → Sign Language** using a 3D CWASA signing avatar and a 502-sign video dictionary.

---

## Features

- **Sign Recognition (`أشِر` / Sign)**
  - Captures webcam frames (`ابدأ الإشارة` / `إنهاء الإشارة`), extracts 3D skeletal/hand/face landmarks via MediaPipe Tasks API, and classifies into **502 KArSL classes** (`31` digits, `36` single letters, `435` words).
  - Displays the Top-1 recognized word/letter in the sentence bar and shows all **Top-5 suggestions** in the **الاقتراحات الأخرى** (*Other suggestions*) panel below for one-click replacement.
  - Supports Arabic text-to-speech (`speechSynthesis`, `ar-EG`), sentence undo/clear, and optional auto-speak per word.

- **Two-Way Conversation (`محادثة` / Conversation)**
  - Shared Deaf ↔ Hearing conversation log (`#log`).
  - Hearing users can type Arabic text or press the circular microphone button (`#fab`) to record speech (with live waveform and timer) and transcribe it to Arabic text via **faster-whisper** (`small`, CPU `int8`, `language="ar"`, `vad_filter=True`).
  - Every message can be signed in real time by the 3D avatar.

- **Sign Dictionary (`القاموس` / Dictionary)**
  - Two-column RTL layout: searchable, categorized word list on the right and a sticky video player on the left with replay and playback speed controls (`1x`, `0.75x`, `0.5x`).
  - Includes **502** reference sign videos from `KArSL_one_signer/` (Signer `01`) indexed by `karsl502_labels.csv` (and supports custom clips in an optional `signs/` folder).

- **3D Signing Avatar**
  - Integrates the **CWASA** (`allcsa.js`) 3D avatar (`marc.jar`) inside an embedded `iframe` with `xslt-polyfill.min.js` for modern Chromium/Edge compatibility.
  - Matches normalized Arabic phrases/words (or falls back to letter-by-letter fingerspelling) against `label_map.json` (`502` entries with SiGML files).



---

## Architecture & Pipeline

### 1. Landmark Extraction & Normalisation (`my_model.py`)
- **Detectors**: MediaPipe Tasks API (`RunningMode.IMAGE`, `BaseOptions.Delegate.CPU`):
  - `pose_landmarker.task`
  - `face_landmarker.task` (`num_faces=1`)
  - `hand_landmarker.task` (`num_hands=2`)
- **Keypoint Layout**: `184` keypoints × `4` channels (`x, y, z, visibility/1.0`) = `736` features per frame:
  - **Pose (`0:6`)**: 6 upper-body landmarks `(11, 12, 13, 14, 15, 16)`, centered at compact row `0` (landmark `11`) and scaled by 2D shoulder distance `(11, 12)`.
  - **Face (`6:142`)**: 136 face landmarks, centered at compact row `1` (landmark `7`) and scaled by 2D iris distance `(474, 469)`.
  - **Right Hand (`142:163`) & Left Hand (`163:184`)**: 21 landmarks each, centered at wrist `0` and scaled by 2D palm distance `(2, 17)`.
- **Live Camera Inference Settings** (`my_model.py`):
  - `MAX_FRAMES = 64` frame sampling cap, `TRIM = True` (`TRIM_MARGIN = 0.12`, `MIN_HAND_FRAMES = 3`), `FORCE_POSE_VISIBILITY = True`.
  - `tsn_midpoint` temporal resampling to `SEQ_LEN = 50` frames.
  - `MASK_BLOCKS = ("face", "z", "vis")` replaces face, `z`, and visibility channels with each model's `input_bn.running_mean` for live webcam robustness.

### 2. Model (`STTransformer` — `s_4_6`)
- `Embed`: `BatchNorm1d(736)` → 4 part-specific linear projections (`24/544/84/84 → 128`) + learned `part_embed` → `LayerNorm(128)` → `GELU`.
- `PosEnc`: Sinusoidal positional encoding (`max_len=50`).
- `6` Spatial-Temporal Transformer blocks (`embed_dim=128`, `num_heads=4`, `dropout=0.5`, `MLP 128 → 512 → 128`).
- `Pool`: Temporal attention pooling (`128 → 64 → 1 → Softmax`) + `Linear(128, 502)`.
- **Parameters**: `1,757,495` trainable parameters per model; **9-checkpoint ensemble** (`models/final/heldout01_{1,2,3}.pt`, `heldout02_{1,2,3}.pt`, `heldout03_{1,2,3}.pt`) averaged in probability space.

---

## Project Structure

| Path | Description |
|---|---|
| `signbridge.py` | Main desktop (`pywebview`) & mobile HTTPS (`ThreadingHTTPServer`) application |
| `my_model.py` | Landmark extraction, normalization, and 9-model ST-Transformer inference engine |
| `models/final/` | 9 trained `.pt` checkpoints (`heldout01_1.pt` – `heldout03_3.pt`) |
| `landmarkers/` | Active MediaPipe `.task` files (`pose_landmarker.task`, `face_landmarker.task`, `hand_landmarker.task`) |
| `karsl502_labels.csv` / `KARSL-502_Labels.xlsx` | 502-class Arabic/English label mapping (`SignID`, `Sign-Arabic`, `Sign-English`) |
| `KArSL_one_signer/` | 502 reference sign videos (`0001.mp4`–`0502.mp4`) + `index.csv` (Signer `01`) |
| `KArSL_avatar/` | 3D CWASA avatar site (`KArSL_avatar/KArSL_avatar/site/`), SiGML files, and generator scripts |
| `xslt-polyfill.min.js` | XSLT polyfill injected into `avatar/embed.html` for Chrome/Edge |
| `Whisper/Whisper/` | Standalone microphone live-transcription prototype (`live_transcribe.py`, `requirements.txt`, `transcript.txt`) |
| `SignBridge_dasboard/` | Streamlit + Plotly analytics dashboard (`signbridge_gold.py`) and `SignBridge_Dashboard_Data/` (EDA, ST-Transformer, Baselines, Error Analysis, Experiment Logs) |
| `landmarkers_new/` | Alternate MediaPipe `.task` bundles (`face.task`, `hand.task`, `pose_full/heavy/lite.task`) |
| `landmarkers_pointers/` | Git LFS pointer stubs (132 bytes each) for landmarker `.task` files |
| `pose_from_repo_main.task` | Reference copy of `pose_landmarker.task` |
| `0300.npz` | Sample KArSL training keypoint archive for class 0300 (`جدار`, 8 sequences) |
| `last_clip.mp4` / `last_result.txt` | Sample webcam clip (`31` frames, `640x480`) and saved `webcam_test.py` output |
| `integration_inventory.txt` | Prior workspace file inventory snapshot |
| `mobile_code.txt` / `mobile_*.crt` / `mobile_*.key` | Auto-generated `--mobile` access token and self-signed HTTPS TLS cert/key |
| `webcam_test.py` | OpenCV webcam recording & 12-variant diagnostic runner |
| `check_npz_normalization.py` | Verifies `.npz` keypoint origin/scale normalization against `my_model.py` |
| `compare_with_frames.py` | Compares extracted video/frame keypoints against `.npz` reference sequences |
| `diagnose_clip.py` | Summarizes extracted clip keypoint statistics vs training reference values |
| `run_signbridge.bat` | Windows batch launcher (sets `OMP/MKL/OPENBLAS_NUM_THREADS=1`; currently targets `signbridge_native.py`) |
| `build_windows.bat` / `SignBridge.spec` | PyInstaller build script and spec for packaging `SignBridge.exe` |
| `build/` / `dist/` | PyInstaller intermediate/output directories |
| `requirements_candidate.txt` | Python dependencies imported by the project scripts |
| `DOC_FACTS.md` | Verified project fact sheet for documentation/reporting |

---

## Setup & Installation

Tested environment: **Windows 11**, **Python 3.14.3** (`.venv`).

1. **Create and activate a virtual environment** (if not already present):
   ```powershell
   python -m venv .venv
   ```

2. **Install Python dependencies**:
   ```powershell
   .venv\Scripts\python.exe -m pip install -r requirements_candidate.txt
   ```
   *(If you already have `.venv` with `torch`, `mediapipe`, `faster-whisper`, and `opencv-python`, make sure `pywebview` is also installed inside `.venv`: `.venv\Scripts\python.exe -m pip install pywebview`.)*

3. **Verify required assets** beside `signbridge.py` and `my_model.py`:
   - `models/final/*.pt` (9 checkpoints)
   - `landmarkers/pose_landmarker.task`, `landmarkers/face_landmarker.task`, `landmarkers/hand_landmarker.task`
   - `karsl502_labels.csv` (or `KARSL-502_Labels.xlsx`)
   - `KArSL_one_signer/` (dictionary videos)
   - `KArSL_avatar/KArSL_avatar/site/` (or `KArSL_avatar/site/`) + `xslt-polyfill.min.js`

---

## How to Run

### Desktop Application
```powershell
.venv\Scripts\python.exe signbridge.py
```

### Mobile Mode (Phone on the same Wi-Fi)
```powershell
.venv\Scripts\python.exe signbridge.py --mobile
```
Open the `https://<local-ip>:8443/?k=<code>` URL printed in the terminal on your phone and accept the self-signed certificate prompt.

### Windows Batch Launcher (`run_signbridge.bat`)
```bat
run_signbridge.bat
```
`run_signbridge.bat` sets `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, and `OPENBLAS_NUM_THREADS=1` before launching Python. Note that line 7 currently references `signbridge_native.py` (which is not present in this folder), whereas the active application script is `signbridge.py`.

### Analytics Dashboard (`SignBridge_dasboard/`)
The project includes a Streamlit + Plotly dashboard (`SignBridge_dasboard/signbridge_gold.py`) that visualizes `SignBridge_Dashboard_Data/`:
- `01_Project_Overview/` & `07_Desktop_Application/`: Project & desktop architecture summaries
- `02_Dataset_EDA/`: Recording counts (`63,469` train / `12,046` test / `75,515` total across `502` classes), `summary_statistics.csv`, and 4 EDA figures (`fig1_recordings_per_signer.png` – `fig4_hand_outliers.png`)
- `03_Deep_Learning/ST_Transformer/` & `08_Experiment_Logs/`: 3-fold LOSO results across 9 runs (`Fold_1..3` × `seed42..44`), per-fold ensemble (`80.03 ± 4.58%` Top-1, `94.03 ± 2.06%` Top-5, `77.99 ± 4.58%` Macro-F1), training histories, and error analysis (`report_worst_classes.csv`, `report_top_confusions.csv`)
- `04_Classical_Baselines/`: LOSO classical baselines (`baselines_loso_results.csv`: Linear SVM, kNN, Random Forest on 672-D hand features) and `Other_Experiments/`

To run the dashboard (requires `streamlit` and `plotly`, which are not pre-installed in `.venv`):
```powershell
.venv\Scripts\python.exe -m pip install streamlit plotly
.venv\Scripts\python.exe -m streamlit run SignBridge_dasboard\signbridge_gold.py
```

### Diagnostic & CLI Commands
```powershell
# Verify model loading, labels, and dummy forward pass
.venv\Scripts\python.exe my_model.py selftest

# Evaluate on dataset keypoint archive (0300.npz = "جدار")
.venv\Scripts\python.exe my_model.py npz 0300.npz

# Run full pipeline on a video clip
.venv\Scripts\python.exe my_model.py video last_clip.mp4

# Interactive OpenCV webcam test (SPACE = record/stop, Q = quit)
.venv\Scripts\python.exe webcam_test.py

# Verify .npz keypoint normalization
.venv\Scripts\python.exe check_npz_normalization.py 0300.npz

# Standalone Whisper microphone transcription
.venv\Scripts\python.exe Whisper\Whisper\live_transcribe.py --lang ar
```

---

## Building Windows Executable

To package the desktop app into `dist\SignBridge\SignBridge.exe` using PyInstaller:
```bat
build_windows.bat
```
*(Ensure `pyinstaller` and all runtime dependencies are installed in the active Python environment.)*

---

## Credits & Licences

- **3D Signing Avatar (`KArSL_avatar/KArSL_avatar/sign-language-avatar/`)**:
  - Fork of [linuxscout/algerianSignLanguage-avatar](https://github.com/linuxscout/algerianSignLanguage-avatar) by **Amine Mami, Mohamed Elfares Slimani, Taha Zerrouki, and Redha Mazari** (Yahia Fares University of Médéa, 2023–2024; *Nafath*, Mada Center, Qatar, 2024). See `KArSL_avatar/KArSL_avatar/sign-language-avatar/CREDITS` for full acknowledgments.
  - Built on **CWASA** (CWA Signing Avatars), **SiGML**, and **HamNoSys**.
  - Repository includes `LICENSE` (**GNU GPL v3**) and `README.md` (`CC BY-NC-4.0`).
- **Dataset & Labels**: KArSL-502 (`KARSL-502_Labels.xlsx` / `karsl502_labels.csv`, `KArSL_one_signer/`).
- **Landmark Extraction**: Google MediaPipe Tasks API (`PoseLandmarker`, `FaceLandmarker`, `HandLandmarker`).
- **Speech-to-Text**: `faster-whisper` (`small`, `ctranslate2`).
