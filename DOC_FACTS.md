# SignBridge (CAI3101) — Report Fact Sheet

> Generated strictly from read-only inspection of the current workspace (`c:\Users\standalone\Desktop\final_aiproject (2)\final_aiproject\final_aiproject`).
> Every fact is tagged `[FILE]`, `[RUN]`, `[LOG]`, or `[NOT FOUND]`. Missing external training logs, notebooks, and repository files are explicitly marked `NOT FOUND` without guessing.

---

## A. Project Tree (depth 3, excluding `.venv`, `__pycache__`, `.git`, `node_modules`)

`[RUN]` Command: `python -c "..."` (depth-3 directory walk)
- `build/` — `[D]` PyInstaller intermediate build directory (`build/SignBridge/` is empty: `0.00 MB, 0 files`) `[RUN]`
- `dist/` — `[D]` PyInstaller output directory (currently empty: `0.00 MB, 0 files`) `[RUN]`
- `KArSL_avatar/` — `[D]` 3D signing avatar assets, SiGML generator scripts, and `sign-language-avatar` fork (`291.00 MB / 305,138,448 bytes, 1,305 files`) `[RUN]`
  - `KArSL_avatar/KArSL_avatar/models/` (`hand.task`, `pose.task`)
  - `KArSL_avatar/KArSL_avatar/sheets/` (`sheet_01.jpg` ... `sheet_499.jpg`)
  - `KArSL_avatar/KArSL_avatar/sign-language-avatar/` (`.github`, `data`, `docs`, `templates`, `tests`, `web-simulator`, `app.py`, `build.py`, `CREDITS`, `LICENSE`, `README.md`, `sigml-reference.md`, etc.)
  - `KArSL_avatar/KArSL_avatar/site/` (`avatars`, `cwa`, `shaders`, `sigml`, `skeletons`, `app.html`, `avatar.js`, `avatar.json`, `cwaclientcfg.json`, `dictionary.json`, `embed.html`, `favicon.svg`, `h2s.xsl`, `index.html`, `label_map.json`)
  - `KArSL_avatar/KArSL_avatar/skeletons_raw/` (`0210.json`)
  - `KArSL_avatar/KArSL_avatar/*.py`, `*.jpg`, `KArSL_site.zip`
- `KArSL_one_signer/` — `[D]` 502 reference sign videos from Signer 01 (`0001.mp4`–`0502.mp4`) + `index.csv` (`13.32 MB / 13,967,080 bytes, 503 files`) `[RUN]`
- `landmarkers/` — `[D]` Active MediaPipe `.task` bundles used by `my_model.py` (`28.97 MB / 30,374,097 bytes, 4 files`) `[RUN]`
- `landmarkers_new/` — `[D]` Alternate MediaPipe `.task` bundles (`face.task`, `hand.task`, `pose_full.task`, `pose_full_v1.task`, `pose_heavy.task`, `pose_lite.task`; `63.72 MB / 66,816,085 bytes, 6 files`) `[RUN]`
- `landmarkers_pointers/` — `[D]` Git LFS pointer stubs (132 bytes each) for the 3 landmarker `.task` files (`0.00 MB / 396 bytes, 3 files`) `[RUN]`
- `models/` — `[D]` Trained ST-Transformer checkpoints (`models/final/heldout01_{1,2,3}.pt`, `heldout02_{1,2,3}.pt`, `heldout03_{1,2,3}.pt`; `60.94 MB / 63,895,950 bytes, 9 files`) `[RUN]`
- `Whisper/` — `[D]` Standalone speech-to-text prototype (`Whisper/Whisper/live_transcribe.py`, `requirements.txt`, `transcript.txt`, plus nested `venv/`; `293.87 MB / 308,149,546 bytes, 4,755 files`) `[RUN]`
- `0300.npz` — `[F]` Sample training keypoint archive for class 0300 (`جدار`), 8 sequences `[RUN]`
- `build_windows.bat` — `[F]` Windows PyInstaller build script targeting `signbridge.py` `[FILE]`
- `check_npz_normalization.py` — `[F]` Diagnostic script verifying `.npz` keypoint normalization `[FILE]`
- `compare_with_frames.py` — `[F]` Diagnostic script comparing live/video MediaPipe extraction against `.npz` `[FILE]`
- `diagnose_clip.py` — `[F]` Diagnostic script summarizing extracted keypoints vs training reference stats `[FILE]`
- `integration_inventory.txt` — `[F]` Prior inventory snapshot of root files and avatar/source paths `[FILE]`
- `KARSL-502_Labels.xlsx` — `[F]` Official KArSL-502 Arabic/English label workbook (`502` rows) `[RUN]`
- `karsl502_labels.csv` — `[F]` CSV export of `KARSL-502_Labels.xlsx` (`502` rows) `[RUN]`
- `last_clip.mp4` — `[F]` Sample recorded webcam clip (`31` frames, `640x480`) `[LOG]` (`last_result.txt:1`)
- `last_result.txt` — `[F]` Saved output of `webcam_test.py` on `last_clip.mp4` `[FILE]`
- `mobile_192.168.1.5.crt` / `mobile_192.168.1.5.key` — `[F]` Self-signed TLS cert/key for HTTPS mobile mode `[FILE]` (`signbridge.py:487-506`)
- `mobile_code.txt` — `[F]` 6-hex-char access token for mobile mode (`signbridge.py:511-514`) `[FILE]`
- `my_model.py` — `[F]` Inference engine connecting 9 ST-Transformer checkpoints + MediaPipe Tasks API `[FILE]`
- `pose_from_repo_main.task` — `[F]` Reference copy of pose landmarker (`9,398,198` bytes) `[RUN]`
- `run_signbridge.bat` — `[F]` Batch launcher (currently points to missing `signbridge_native.py`) `[FILE]` (`run_signbridge.bat:7`)
- `signbridge.py` — `[F]` Main desktop & mobile web-UI application (`pywebview` + `ThreadingHTTPServer`) `[FILE]`
- `SignBridge.spec` — `[F]` PyInstaller spec file for `signbridge.py` `[FILE]`
- `tempCodeRunnerFile.py` — `[F]` Temporary editor runner file `[FILE]`
- `webcam_test.py` — `[F]` OpenCV webcam capture + 12-variant diagnostic runner `[FILE]`
- `xslt-polyfill.min.js` — `[F]` XSLT polyfill injected into `avatar/embed.html` for Chrome/Edge `[FILE]` (`signbridge.py:442-447`)

---

## B. Environment & Imports

`[RUN]` Command: `.venv\Scripts\python.exe -c "import platform, sys, importlib.metadata as md; ..."`
- **OS**: `Windows-11-10.0.26300-SP0` `[RUN]`
- **Python (`.venv`)**: `3.14.3 (tags/v3.14.3:323c59a, Feb  3 2026, 16:04:56) [MSC v.1944 64 bit (AMD64)]` `[RUN]`
- **Installed versions in `.venv`**:
  - `torch`: `2.15.0` `[RUN]`
  - `numpy`: `2.5.5` `[RUN]`
  - `opencv-python`: `5.1.0.95` `[RUN]`
  - `mediapipe`: `1.3.0` `[RUN]`
  - `PySide6`: `6.12.1` `[RUN]`
  - `faster-whisper`: `1.2.1` `[RUN]`
  - `ctranslate2`: `4.9.2` `[RUN]`
  - `sounddevice`: `0.5.6` `[RUN]`
  - `scikit-learn`: `1.9.1` `[RUN]`
  - `pandas`: `3.1.1` `[RUN]`
  - `matplotlib`: `3.11.2` `[RUN]`
  - `openpyxl`: `3.1.5` `[RUN]`
  - `pywebview`: `6.2.1` `[RUN]`

`[RUN]` AST import scan across `signbridge.py`, `my_model.py`, `check_npz_normalization.py`, `compare_with_frames.py`, `diagnose_clip.py`, `webcam_test.py`, `Whisper/Whisper/live_transcribe.py`:
- Third-party packages directly imported: `cryptography`, `faster-whisper`, `mediapipe`, `numpy`, `opencv-python` (`cv2`), `openpyxl`, `pandas`, `pywebview` (`webview`), `sounddevice`, `torch`.
- `PySide6`, `scikit-learn`, `matplotlib`, `ctranslate2` are installed in `.venv` but NOT directly imported by any `.py` file in this workspace (`ctranslate2` is a transitive dependency of `faster-whisper`; `PySide6` is only referenced in a comment at `my_model.py:29-30`).
- Saved to `requirements_candidate.txt`.

---

## C. Dataset

- **Number of classes**: `502` `[FILE]` (`my_model.py:212,331`, `karsl502_labels.csv`)
- **Labels file (`karsl502_labels.csv` / `KARSL-502_Labels.xlsx`)**:
  - Columns: `['SignID', 'Sign-Arabic', 'Sign-English']` `[RUN]`
  - Total rows: `502` `[RUN]`
  - Breakdown by `Sign-Arabic` string type (`[RUN]` via Python on `karsl502_labels.csv`):
    - Digits (`isdigit()`): `31` `[RUN]`
    - Single letters (`len == 1` and not digit): `36` `[RUN]`
    - Words (`len > 1` and not digit): `435` `[RUN]`
- **Sequence shape & keypoint layout**:
  - Raw `.npz` sequence shape in `0300.npz`: `(T, 184, 4)` (`dtype=float64`), e.g. `(41, 184, 4)`, `(35, 184, 4)`, `(32, 184, 4)`, `(40, 184, 4)`, `(31, 184, 4)`, `(36, 184, 4)` (`8` sequences in `0300.npz`) `[RUN]`
  - Fixed model input constants (`my_model.py:60-76`):
    - `SEQ_LEN = 50`, `FEAT_NUM = 184`, `FEAT_DIM = 4` (flattened to `736` features per frame) `[FILE]` (`my_model.py:60,343`)
    - Pose: `6` keypoints (`POSE_IDX = (11, 12, 13, 14, 15, 16)`, `SL_POSE = slice(0, 6)`, cols `0:24`) `[FILE]` (`my_model.py:61,72-73,343`)
    - Face: `136` keypoints (`FACE_IDX` length `136`, `SL_FACE = slice(6, 142)`, cols `24:568`) `[FILE]` (`my_model.py:62-74,83,343`)
    - Right hand slot: `21` keypoints (`SL_RH = slice(142, 163)`, cols `568:652`) `[FILE]` (`my_model.py:72,75,343`)
    - Left hand slot: `21` keypoints (`SL_LH = slice(163, 184)`, cols `652:736`) `[FILE]` (`my_model.py:72,76,343`)
- **Recordings per signer and split**: `[NOT FOUND]` in this workspace (only `0300.npz` with 8 sequences from signer `03` and `KArSL_one_signer/index.csv` with `502` clips from signer `01` are present).
- **EDA outputs (`dataset_counts.csv`, `summary_statistics.csv`) and EDA figures**: `[NOT FOUND]` in this workspace.

---

## D. Landmark Extraction and Normalisation

### MediaPipe `.task` Models (`[RUN]` sizes & SHA-256)
- `landmarkers/face_landmarker.task`: `3,758,596` bytes | `sha256=64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff` `[RUN]`
- `landmarkers/hand_landmarker.task`: `7,819,105` bytes | `sha256=fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1` `[RUN]`
- `landmarkers/pose_landmarker.task`: `9,398,198` bytes | `sha256=5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1` `[RUN]`
- `landmarkers/pose_landmarker_google_latest.task.bak`: `9,398,198` bytes | `sha256=5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1` `[RUN]`
- `landmarkers_new/face.task`: identical SHA-256 to `landmarkers/face_landmarker.task` `[RUN]`
- `landmarkers_new/hand.task`: identical SHA-256 to `landmarkers/hand_landmarker.task` `[RUN]`
- `landmarkers_new/pose_full.task`: `9,398,198` bytes | `sha256=4eaa5eb7a98365221087693fcc286334cf0858e2eb6e15b506aa4a7ecdcec4ad` `[RUN]`
- `landmarkers_new/pose_full_v1.task`: identical SHA-256 to `landmarkers/pose_landmarker.task` `[RUN]`
- `landmarkers_new/pose_heavy.task`: `30,664,242` bytes | `sha256=64437af838a65d18e5ba7a0d39b465540069bc8aae8308de3e318aad31fcbc7b` `[RUN]`
- `landmarkers_new/pose_lite.task`: `5,777,746` bytes | `sha256=59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a` `[RUN]`
- `landmarkers_pointers/*.task`: `132` bytes each (Git LFS pointer stubs) `[RUN]`
- `pose_from_repo_main.task`: `9,398,198` bytes | identical SHA-256 to `landmarkers/pose_landmarker.task` `[RUN]`

### Extractor Options & Index Lengths (`my_model.py`)
- **API & Running Mode**: MediaPipe Tasks API (`vision.PoseLandmarker`, `vision.FaceLandmarker`, `vision.HandLandmarker`) with `BaseOptions.Delegate.CPU` and `vision.RunningMode.IMAGE` `[FILE]` (`my_model.py:186-195`).
- **Options**: `num_faces=1`, `num_hands=NUM_HANDS` (`2`) `[FILE]` (`my_model.py:57,193,195`).
- **Index list lengths**: `POSE_NUM = 6` (`POSE_IDX` len 6), `FACE_NUM = 136` (`FACE_IDX` len 136), `HAND_NUM = 21` `[FILE]` (`my_model.py:61-72,83`).

### Per-Part Normalisation Formulas (`my_model.py:87-112`, verified on `0300.npz` by `check_npz_normalization.py`)
- **Pose (`pose_block`)**: `x, y, z, visibility` for `POSE_IDX`; subtract `arr[0, :3]` (compact row `0` = landmark `11`); divide `[:, :3]` by 2D Euclidean distance `hypot(dx, dy)` between landmarks `(11, 12)` (clamped `>= 1e-6`). If `FORCE_POSE_VISIBILITY = True`, set `arr[:, 3] = 1.0`. `[FILE]` (`my_model.py:52,77,81,92-98`)
- **Face (`face_block`)**: `x, y, z, 1.0` for `FACE_IDX`; subtract `arr[1, :3]` (compact row `1` = landmark `7`); divide `[:, :3]` by 2D Euclidean distance between iris landmarks `(474, 469)`. `[FILE]` (`my_model.py:78,80,101-105`)
- **Hands (`hand_block`)**: `x, y, z, 1.0` for `0..20`; subtract `arr[0, :3]` (wrist); divide `[:, :3]` by 2D Euclidean distance between `(2, 17)` (thumb MCP, pinky MCP). `[FILE]` (`my_model.py:79,108-112`)
- `[RUN]` `check_npz_normalization.py 0300.npz`: All 8 sequences PASS (`pose_origin_zero` worst `0.0`, `pose_scale` worst `2.220446049250313e-16`, `face_scale` worst `3.3306690738754696e-16`, `rh_origin_zero` `0.0`, `rh_scale` `2.220446049250313e-16`, `lh_origin_zero` `0.0`, `lh_scale` `2.220446049250313e-16`, `face_zero_rows = [(1,)]`).

### Differences: Training Extraction vs Live Extraction (`my_model.py`)
- Original repository extractor (`mediapipe_utils.py`, `data_preparation.py`): `[NOT FOUND]` in this workspace.
- Differences documented inside `my_model.py` itself:
  1. `MAX_FRAMES = 64`: live extraction subsamples input frames to at most 64 frames before MediaPipe `[FILE]` (`my_model.py:47,405`).
  2. `TRIM = True`, `TRIM_MARGIN = 0.12`, `MIN_HAND_FRAMES = 3`: live extraction trims leading/trailing frames without detected hands `[FILE]` (`my_model.py:48-50,138-148`).
  3. `FORCE_POSE_VISIBILITY = True`: overrides webcam pose visibility to `1.0` because webcams give low visibility values vs `~1.0` in training data `[FILE]` (`my_model.py:52,96-97`).
  4. `MASK_BLOCKS = ("face", "z", "vis")`: at inference time, replaces the face block (cols `24:568`), all `z` channels, and all `vis` channels with each model's `input_bn.running_mean` `[FILE]` (`my_model.py:53-56,343-365,442-444`).

---

## E. Model (ST-Transformer in `my_model.py:212-297`)

Architecture `s_4_6`: `head_size=32`, `num_heads=4` (`embed_dim d = 128`), `num_layers=6`, `num_classes=502`, `dropout=0.5`. `[FILE]` (`my_model.py:212-213,286-287`)
- **Modules**:
  - `embedding` (`Embed`): `BatchNorm1d(736)` -> 4 linear projections (`pose_proj: 24->128`, `face_proj: 544->128`, `rh_proj: 84->128`, `lh_proj: 84->128`) -> `+ part_embed (1,1,4,128)` -> `LayerNorm(128)` -> `GELU()` `[FILE]` (`my_model.py:248-269`)
  - `pos_encoder` (`PosEnc`): sinusoidal positional encoding (`max_len=50`, base `1e5`) `[FILE]` (`my_model.py:235-246`)
  - `dropout`: `Dropout(0.5)` `[FILE]` (`my_model.py:286`)
  - `blocks`: `6` Transformer blocks, each with `spatial_attention` (`MultiheadAttention(128, 4, dropout=0.5)` + `LayerNorm(128)`), `temporal_attention` (`MultiheadAttention(128, 4, dropout=0.5)` + `LayerNorm(128)`), `mlp` (`Linear(128,512) -> GELU -> Dropout(0.5) -> Linear(512,128) -> Dropout(0.5)` + `LayerNorm(128)`) `[FILE]` (`my_model.py:214-233,287`)
  - `attention_pool` (`Pool`): `Linear(128, 64) -> Tanh -> Linear(64, 1) -> Softmax(dim=1)` over time after `x.mean(dim=2)` `[FILE]` (`my_model.py:271-278,295`)
  - `fc`: `Linear(128, 502)` `[FILE]` (`my_model.py:289`)

`[RUN]` Parameter counts (`.venv\Scripts\python.exe` on `my_model._make_model()`):
- **Total**: `1,757,495` (all `1,757,495` trainable)
- `embedding`: `96,960`
- `pos_encoder`: `0`
- `dropout`: `0`
- `blocks`: `1,587,456` (`6` blocks × `264,576` each: `spatial_attention=66,048`, `spatial_norm=256`, `temporal_attention=66,048`, `temporal_norm=256`, `mlp=131,712`, `mlp_norm=256`)
- `attention_pool`: `8,321`
- `fc`: `64,758`

---

## F. Training

- `08_Experiment_Logs`, training notebooks, and training scripts: `[NOT FOUND]` in this workspace.
- Optimizer, scheduler, epochs, batch size, seeds, loss, augmentation, validation split, checkpoint rule: `[NOT FOUND]` in this workspace.
- Inferred only from checkpoint filenames in `models/final/`: `9` checkpoints (`heldout01_{1,2,3}.pt`, `heldout02_{1,2,3}.pt`, `heldout03_{1,2,3}.pt`) `[RUN]`.

---

## G. Results

- `results_9_runs.csv`, per-fold ensemble table, baseline v1, `baselines_loso_results.csv`, `report_worst_classes.csv`, `report_top_confusions.csv`, and raw metrics files: `[NOT FOUND]` in this workspace.
- **Measured results present in workspace**:
  - `[LOG]` `last_result.txt:1-15`: `webcam_test.py` on `last_clip.mp4` (`31` frames, `640x480`), 12-variant sweep (`time: 7.9s`), app default (`mirrored=False | no face, no z, no vis`, `agree=0.44`): `جدار 35% | خيانة 12% | أمام 12% | وسادة ( مخدة) 7% | ضغط الدم 4%`.
  - `[RUN]` `my_model.py npz 0300.npz 8` (expected word `جدار`): `8/8` top-1 correct across all 6 `MASK_VARIANTS` (`all blocks`, `no face`, `no face, no z`, `no face, no z, no vis`, `swap hand slots`, `swap + no face, z, vis`).
  - `[RUN]` `compare_with_frames.py KArSL_one_signer/0300.mp4 0300.npz`: `0300.mp4` (`36` frames, `854x480`, aspect `1.779`) vs `03_03_0300_(14_02_18_16_19_01)_c` (`41` frames) -> `pose presence agreement: 1.00, median |diff|: 0.2296`, `face presence agreement: 0.00`, `right_hand_slot: 0.92 / 0.3168`, `left_hand_slot: 0.61 / 0.4424`.

---

## H. Figures

`[RUN]` Search for all `.png`, `.svg`, `.pdf` files outside `.venv`/`venv`:
- No `.png` figures exist in this workspace `[NOT FOUND]`.
- `KArSL_avatar/KArSL_avatar/site/favicon.svg` (`4,266` bytes) and `KArSL_avatar/KArSL_avatar/sign-language-avatar/web-simulator/favicon.svg` (`4,266` bytes) — UI favicon icon `[RUN]`.
- 6 reference PDFs in `KArSL_avatar/KArSL_avatar/sign-language-avatar/docs/` (`An intro to eSignEditor and HNS.pdf`, `eSIGN-D23rev2.pdf`, `eSIGNApproach.pdf`, `HamNoSysFonts.pdf`, `HNS-intro-guide.pdf`, `HNS4.1.pdf`) — HamNoSys/eSIGN reference manuals `[FILE]` (`README.md:287-293`).

---

## I. Application (`signbridge.py` & `my_model.py`)

- **Note**: `signbridge_native.py` is `[NOT FOUND]`; the active application file is `signbridge.py` `[FILE]`.
- **Technology stack**: `pywebview` `6.2.1` desktop window + `ThreadingHTTPServer` (`127.0.0.1` or HTTPS with `cryptography` self-signed cert for `--mobile`), `opencv-python` `5.1.0.95`, `numpy` `2.5.5`, `torch` `2.15.0`, `mediapipe` `1.3.0`, `faster-whisper` `1.2.1` `[FILE]` (`signbridge.py:20,471-537`), `[RUN]`.
- **Tabs & features in `signbridge.py`**:
  - `#sign` (`signbridge.py:91-97`): Camera stream, `ابدأ الإشارة`/`إنهاء الإشارة` (`LIVE_JS`, `signbridge.py:184-213`), recognized words + **الاقتراحات الأخرى** (`#altsBox`, top-5 selectable chips), Speak / Undo / Clear / Send, auto-speak checkbox.
  - `#chat` (`signbridge.py:100-106`): Two-way Deaf/Hearing conversation log (`#log`), text input, WhatsApp-style circular mic button (`#fab`) with live waveform (`#recbar`, `signbridge.py:249-280`) that transcribes speech via Whisper and sends it as text.
  - `#dict` (`signbridge.py:107-111`): Two-column RTL layout (searchable word list + categories on right, sticky video player + speed `1`/`0.75`/`0.5` + replay on left).
  - `#about` (`signbridge.py:112-115`): Bilingual Arabic/English overview.
  - `#avatarBox` (`signbridge.py:117-118`): Sticky 3D signing avatar iframe (`embed.html`).
- **Dictionary videos**: `load_signs()` returns `502` entries from `KArSL_one_signer/` (`0001.mp4`–`0502.mp4`) matched with `karsl502_labels.csv` (`c="عام"`); also supports optional `signs/` folder `[FILE]` (`signbridge.py:327-340`), `[RUN]`.
- **Whisper**: `WhisperModel("small", device="cpu", compute_type="int8")`, `language="ar"`, `vad_filter=True` `[FILE]` (`signbridge.py:311-322`).
- **Avatar integration**: `CWASA` (`allcsa.js`) loaded inside `iframe#avatar` pointing to `avatar/embed.html` with `xslt-polyfill.min.js` injected (`signbridge.py:442-447`). Text is matched against `label_map.json` (`502` entries, all `502` have `sigml` `[RUN]`), SiGML fragments are fetched and concatenated into `<sigml>...</sigml>`, and played via `CWASA.playSiGMLText(...)` `[FILE]` (`signbridge.py:216-237`). All 5 required avatar files + `xslt-polyfill.min.js` exist on disk `[RUN]`.
- **Top-5 menu**: `Api.predict` returns `self._model.predict(frames)[:5]` `[FILE]` (`signbridge.py:303`); UI highlights the active word in `#words` and renders its Top-5 suggestions in `#altsBox` (`#alts`) `[FILE]` (`signbridge.py:94,203-211`).
- **`my_model.py` config & timing**:
  - `VERSION = "v10-safe-imports"`, `MASK_BLOCKS = ('face', 'z', 'vis')`, `NUM_HANDS = 2`, `9` `.pt` files loaded `[RUN]`.
  - Measured time of `my_model.predict()` on `last_clip.mp4` (`31` frames, `22` hand frames, `30` after trim): 1st call `2.7977s`, **2nd call `2.4214s`** (`top1=('جدار', 0.40407222509384155)`, `agreement_top1=0.4444444444444444`) `[RUN]`.

### Verification Status Table
| Component / Check | Status | Evidence |
|---|---|---|
| `my_model.py selftest` | Tested (code + dummy tensor) | `[RUN]` `models loaded: 9 | labels: 502 | dummy output shape: (1, 502)` |
| `my_model.py npz 0300.npz 8` | Tested on dataset sample | `[RUN]` `8/8` top-1 correct across all 6 mask variants |
| `my_model.predict(last_clip.mp4)` | Tested on saved webcam clip | `[RUN]` 2nd call `2.4214s` -> `جدار` (`40.4%`) |
| `webcam_test.py` on `last_clip.mp4` | Tested on real webcam (prior log) | `[LOG]` `last_result.txt` (`31` frames, `640x480`, `7.9s`) |
| `signbridge.build_page()` | Tested (code-only HTML build) | `[RUN]` `OK, bytes: 97434` |
| Desktop `pywebview` GUI / live mic / CWASA browser render | Not tested in this session | `[NOT FOUND]` (no interactive GUI/audio/browser test run here) |
| `--mobile` HTTPS on real phone | Not tested in this session | `[NOT FOUND]` |

---

## J. How to Run

1. **Create/activate venv & install dependencies**:
   ```powershell
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements_candidate.txt
   ```
   (From `signbridge.py:2`: `pip install pywebview opencv-python numpy faster-whisper cryptography`; `build_windows.bat:6` also lists `pyinstaller`.)
2. **Required files beside `signbridge.py` & `my_model.py`**:
   - `models/final/*.pt` (9 checkpoints) `[FILE]` (`my_model.py:6,335-340`)
   - `landmarkers/{pose_landmarker.task, face_landmarker.task, hand_landmarker.task}` `[FILE]` (`my_model.py:4,173-181`)
   - `karsl502_labels.csv` (or `KARSL-502_Labels.xlsx`) `[FILE]` (`my_model.py:7,308-332`)
   - `KArSL_one_signer/` (502 `.mp4` files), `KArSL_avatar/KArSL_avatar/site/` (or `KArSL_avatar/site/`), `xslt-polyfill.min.js` `[FILE]` (`signbridge.py:5,334-347`)
3. **Run commands**:
   - Desktop: `.venv\Scripts\python.exe signbridge.py` `[FILE]` (`signbridge.py:3`)
   - Mobile (same Wi-Fi): `.venv\Scripts\python.exe signbridge.py --mobile` `[FILE]` (`signbridge.py:4`)
   - Launcher `.bat`: `run_signbridge.bat` currently calls `".venv\Scripts\python.exe" "signbridge_native.py" %*` which fails because `signbridge_native.py` does not exist `[FILE]` (`run_signbridge.bat:7`), `[RUN]`.

---

## K. Credits and Licences

- **ST-Transformer repository (URL, LICENSE, authors)**: `[NOT FOUND]` in this workspace.
- **KArSL dataset citation text**: `[NOT FOUND]` in this workspace.
- **MediaPipe / Whisper / faster-whisper licences**: `[NOT FOUND]` as local licence files in this workspace (only `Whisper/Whisper/requirements.txt` listing `faster-whisper>=1.0.0`, `sounddevice>=0.4.6`, `numpy` `[FILE]`).
- **Avatar (`KArSL_avatar/KArSL_avatar/sign-language-avatar/`)**:
  - Fork of `https://github.com/linuxscout/algerianSignLanguage-avatar` by **Amine Mami, Mohamed Elfares Slimani, Taha Zerrouki, and Redha Mazari** (Yahia Fares Univ. of Médéa 2023–2024; *Nafath*, Mada Center, Qatar, 2024), acknowledging Youcef Benyahia, Mrs. Dharbou Maroua, and teachers of the School for the Deaf in Beni Slimane, Medea `[FILE]` (`CREDITS:1-38`).
  - `LICENSE` file: **GNU General Public License Version 3 (GPL-3.0)** `[FILE]` (`LICENSE:1-2`).
  - `README.md` mentions `[CC BY-NC-4.0](LICENSE)` `[FILE]` (`README.md:322`), plus references to CWASA, SiGML, HamNoSys, and DictaSign `[FILE]` (`README.md:311-318`).

---

## UNCERTAIN / NOT FOUND / CONTRADICTIONS

1. **Missing Training / Evaluation Artifacts (`NOT FOUND`)**: `08_Experiment_Logs`, `results_9_runs.csv`, per-fold ensemble tables, baseline v1, `baselines_loso_results.csv`, `report_worst_classes.csv`, `report_top_confusions.csv`, `dataset_counts.csv`, `summary_statistics.csv`, EDA PNG figures, `mediapipe_utils.py`, `data_preparation.py`, training notebooks/scripts, ST-Transformer repo URL/LICENSE, and KArSL citation text are all absent from this workspace.
2. **`signbridge_native.py` vs `signbridge.py`**: `run_signbridge.bat:7` and `my_model.py:3` reference `signbridge_native.py`, which does not exist; `signbridge.py`, `build_windows.bat:3`, and `SignBridge.spec:14` use `signbridge.py`.
3. **Avatar License Contradiction**: `KArSL_avatar/KArSL_avatar/sign-language-avatar/README.md:322` states `CC BY-NC-4.0`, whereas the linked `LICENSE` file in the same folder is `GNU GENERAL PUBLIC LICENSE Version 3`.
4. **`landmarkers_pointers/`**: Contains 132-byte Git LFS pointer files, not usable `.task` models (active models are in `landmarkers/`).
5. **Unused `.venv` packages**: `PySide6`, `scikit-learn`, `matplotlib` are installed in `.venv` but not imported by any `.py` file in this workspace.
6. **`compare_with_frames.py` face mismatch**: Running `compare_with_frames.py` on `KArSL_one_signer/0300.mp4` vs `0300.npz` gave `face presence agreement: 0.00` (different recording/signer/cropping than `03_03_0300_(14_02_18_16_19_01)_c`).

---

## Top 20 Most Important Facts for the Report Writer

1. **502 Classes Breakdown**: `karsl502_labels.csv` has `502` classes: `31` digits, `36` single letters, `435` words (`[RUN]` on `karsl502_labels.csv`).
2. **Input Tensor Shape**: Each sequence is `(T, 184, 4)` in `.npz` (`0300.npz` `[RUN]`), resampled via `tsn_midpoint` to `(1, 50, 736)` (`SEQ_LEN=50, FEAT_NUM=184, FEAT_DIM=4`, `my_model.py:60,127-135,431`).
3. **Keypoint Layout**: `6` pose + `136` face + `21` right-hand + `21` left-hand = `184` keypoints × 4 (`x, y, z, vis/1.0`) (`my_model.py:60-76`).
4. **Per-Part Normalisation**: Pose relative to compact row `0` (shoulder `11`) scaled by `(11,12)`; face relative to compact row `1` (landmark `7`) scaled by iris `(474,469)`; hands relative to wrist `0` scaled by `(2,17)` (`my_model.py:77-112`, verified on `0300.npz` `[RUN]`).
5. **Model Architecture (`s_4_6`)**: ST-Transformer with `embed_dim=128` (`head_size=32, num_heads=4`), `6` spatial-temporal blocks, `dropout=0.5`, attention pooling, `502`-class linear head (`my_model.py:212-297`).
6. **Exact Parameter Count**: `1,757,495` total trainable parameters (`embedding=96,960`, `blocks=1,587,456`, `attention_pool=8,321`, `fc=64,758`) (`[RUN]`).
7. **9-Model Ensemble**: `models/final/` contains `9` checkpoints (`heldout01_{1,2,3}.pt`, `heldout02_{1,2,3}.pt`, `heldout03_{1,2,3}.pt`), averaged in probability space (`my_model.py:388-396,445-446`, `[RUN]`).
8. **Live Camera Masking**: `MASK_BLOCKS = ('face', 'z', 'vis')` replaces face, `z`, and visibility channels with each model's `input_bn.running_mean` (`my_model.py:53-56,442-444`).
9. **Live Frame Budget & Trimming**: `MAX_FRAMES=64`, `TRIM=True`, `TRIM_MARGIN=0.12`, `MIN_HAND_FRAMES=3`, `FORCE_POSE_VISIBILITY=True`, `NUM_HANDS=2` (`my_model.py:47-57`).
10. **Measured Inference Latency**: `2.4214s` on 2nd `my_model.predict()` call (`2.7977s` on 1st) for `last_clip.mp4` (`31` frames, `22` hand frames, `30` trimmed) (`[RUN]`).
11. **Dataset Sample Accuracy**: `my_model.py npz 0300.npz 8` achieved `8/8` top-1 accuracy (`جدار`) across all 6 mask variants (`[RUN]`).
12. **Active MediaPipe Models**: `pose_landmarker.task` (`9,398,198` B), `face_landmarker.task` (`3,758,596` B), `hand_landmarker.task` (`7,819,105` B) in `RunningMode.IMAGE` on CPU (`my_model.py:186-195`, `[RUN]`).
13. **Speech-to-Text**: `faster-whisper` `small` model (`device="cpu"`, `compute_type="int8"`, `language="ar"`, `vad_filter=True`) (`signbridge.py:311-322`).
14. **Voice UX Behaviour**: Circular `#fab` button records WAV at `16 kHz` and sends transcribed Arabic text to the conversation log (no audio bubble) (`signbridge.py:249-280`).
15. **Top-5 Suggestions UI**: Predictions return top-5 (`Api.predict`, `signbridge.py:303`); `#altsBox` ("الاقتراحات الأخرى") displays all 5 below the sentence for one-click replacement (`signbridge.py:94,203-211`).
16. **Dictionary**: `502` videos from `KArSL_one_signer/` (Signer `01`), arranged in a 2-column RTL layout (words/search on right, sticky player on left) (`signbridge.py:107-111,327-334`, `[RUN]`).
17. **3D Avatar**: CWASA (`allcsa.js`) + `marc.jar` + `xslt-polyfill.min.js` + `label_map.json` (`502` entries with SiGML) inside `iframe#avatar` (`signbridge.py:216-237,442-447`, `[RUN]`).
18. **Mobile Mode**: `--mobile` serves HTTPS on port `8443` with a self-signed cert (`cryptography`) and cookie token `mobile_code.txt` (`signbridge.py:487-524`).
19. **Broken `.bat` Launcher**: `run_signbridge.bat:7` calls `signbridge_native.py` (`NOT FOUND`); actual entry point is `signbridge.py`.
20. **Missing Training Logs**: `08_Experiment_Logs`, `results_9_runs.csv`, LOSO baselines, error-analysis CSVs, and EDA figures are `NOT FOUND` in this workspace and must be sourced from the training repo/logs before final report submission.
