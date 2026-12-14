# SignBridge --- Desktop Application

## 1. Application Overview

SignBridge is implemented as a native Python desktop application using
**PySide6 (Qt)**. The main application entry point is:

`signbridge_native.py`

The main window is implemented by the `App(QMainWindow)` class. The
application startup code creates a `QApplication`, instantiates `App`,
displays the main window, and starts the Qt event loop.

The application is designed to bring several communication-support
features into one desktop interface.

## 2. Main Features

The current application structure includes these feature areas:

  -----------------------------------------------------------------------
  Feature                             Purpose
  ----------------------------------- -----------------------------------
  Sign-to-Text                        Captures sign-language input and
                                      predicts the corresponding Arabic
                                      sign word using the recognition
                                      pipeline.

  Speech-to-Text                      Records spoken input and converts
                                      it into text using Whisper-based
                                      speech recognition.

  Text-to-Sign                        Presents sign output through an
                                      avatar-oriented feature.

  Video Dictionary                    Allows users to browse
                                      sign-language vocabulary through
                                      video examples.

  Conversation                        Provides a shared interface for
                                      communication features.

  Emergency                           Provides an emergency-related
                                      communication screen.

  About                               Displays project/application
                                      information.
  -----------------------------------------------------------------------

Feature names describe the intended application modules. Verify each
feature in the final running build before describing it as fully
operational.

## 3. Known Technology Stack

-   **Python** --- application logic and integration.
-   **PySide6 / Qt** --- desktop interface and Qt event handling.
-   **OpenCV** --- camera and video processing.
-   **MediaPipe Tasks** --- pose, face, and hand landmark extraction for
    sign recognition.
-   **PyTorch** --- deep-learning model implementation and inference.
-   **Whisper / faster-whisper** --- speech-to-text integration.
-   **NumPy** --- numerical and landmark data processing.

Record exact installed package versions from the final deployment
environment rather than assuming that development-machine versions are
the final requirements.

## 4. Sign-to-Text Recognition Pipeline

The sign-recognition path is designed around the following stages:

1.  Read frames from the camera or a video source.
2.  Use MediaPipe landmarkers to extract pose, face, and hand landmarks.
3.  Arrange the extracted values into the model's expected feature
    representation.
4.  Sample or prepare the sequence to the required temporal length.
5.  Pass the prepared sequence to the trained ST-Transformer.
6.  Convert the predicted class index into its Arabic sign label.
7.  Display the prediction in the desktop interface.

The final model uses 50 frames and 736 values per frame (184 landmarks ×
4 values). The classifier predicts one of 502 KArSL-502 classes.

The model and landmark assets must be present at the paths expected by
the application. The model integration module and the exact asset paths
should be checked against the final local project copy.

## 5. Speech-to-Text

The application includes a Whisper-based speech-to-text worker
integrated with the Qt application. The implementation uses a background
`QThread` worker so audio transcription does not need to block the main
interface.

The shared recording flow is coordinated through application methods
such as:

-   `App.start_recording()`
-   `App.stop_recording()`

The local environment may require additional packages and a correctly
configured audio input device. In particular, verify the installed
Whisper package and audio dependencies before demonstrating recording.

## 6. Running the Desktop Application

From the project directory containing `signbridge_native.py`, the
expected launch command is:

``` powershell
python signbridge_native.py
```

Run this command using the same Python interpreter/environment in which
the application's dependencies are installed.

If the application reports a missing module, install the dependency into
that interpreter rather than a different system Python installation. If
the project uses a virtual environment, invoke its interpreter
explicitly, for example:

``` powershell
.\.venv\Scripts\python.exe signbridge_native.py
```

The exact virtual-environment path may differ depending on where the
project is stored.

## 7. Important Runtime Dependencies and Assets

Before a live demonstration, verify that the project contains and can
load:

-   The trained ST-Transformer model/checkpoint or exported inference
    model used by the application.
-   The class-index-to-Arabic-label mapping for all 502 classes.
-   MediaPipe task files required for pose, face, and hand landmark
    detection.
-   Any avatar assets and sign-dictionary video files required by their
    respective screens.
-   Whisper model files or a working model-download/cache setup.
-   Camera and microphone access, plus required audio packages.

Do not assume that a file exists just because an earlier experiment or
backup folder contained it. Confirm the actual paths referenced by the
current application code.

## 8. Pre-Demonstration Checklist

-   [ ] The application starts from the intended Python environment.
-   [ ] The main window opens without import errors.
-   [ ] Camera access works.
-   [ ] MediaPipe landmark extraction runs.
-   [ ] The recognition model loads successfully.
-   [ ] The class-label mapping returns the correct Arabic labels.
-   [ ] Speech-to-text can access the microphone and complete a
    transcription.
-   [ ] Text-to-Sign/avatar assets load.
-   [ ] Video Dictionary content opens.
-   [ ] Conversation and Emergency screens open.
-   [ ] The application handles missing camera/audio devices gracefully.

## 9. Known Scope and Cautions

-   Sign recognition performance measured on KArSL-502 offline test data
    is not a guarantee of equivalent live-camera performance.
-   Live webcam testing has been limited; do not claim broad real-world
    validation without further testing.
-   Speech recognition depends on microphone quality, background noise,
    language configuration, and installed model dependencies.
-   The application should be described as an academic prototype unless
    a separate deployment and user evaluation has been completed.
-   Keep the desktop application's runtime status separate from the
    offline model's evaluation metrics.

## 10. Suggested Screenshots to Add

Add screenshots from the actual running application, not mockups:

1.  Main application window.
2.  Sign-to-Text screen with a successful prediction.
3.  Speech-to-Text screen after a transcription.
4.  Text-to-Sign/avatar screen.
5.  Video Dictionary screen.
6.  Conversation screen.
7.  Emergency screen.
8.  About screen.

Use clear filenames such as `01_main_window.png`, `02_sign_to_text.png`,
and so on.

------------------------------------------------------------------------

**Status:** This document records the known desktop architecture and
feature structure. Confirm current feature behavior, exact asset paths,
and dependency versions against the final local application before
presentation or submission.
