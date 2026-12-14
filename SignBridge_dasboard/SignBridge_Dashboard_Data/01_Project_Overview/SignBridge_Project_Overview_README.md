# SignBridge --- Project Overview

**Project type:** AI-powered desktop application for Arabic Sign
Language support\
**Primary task:** Word-level Arabic Sign Language recognition and
communication assistance\
**Dataset:** KArSL-502\
**Status:** Research prototype / academic project

## 1. Project Summary

SignBridge is a desktop application designed to help reduce
communication barriers between Deaf or hard-of-hearing people who use
Arabic Sign Language and people who do not understand sign language.

The project combines computer vision, deep learning, speech recognition,
and a graphical desktop interface. Its main recognition component
analyzes body, face, and hand landmarks extracted from video frames and
predicts the corresponding sign-language word.

SignBridge is an academic prototype. Its reported model performance
comes from controlled offline evaluation; it should not be described as
proof of reliable real-world performance in every lighting condition,
camera setup, signer, or conversation.

## 2. Problem and Motivation

Everyday communication can be difficult when two people do not share a
spoken or signed language. A person who uses sign language may face
barriers when communicating with people who have not learned it,
especially in common situations such as asking for help, requesting
information, or having a basic conversation.

SignBridge explores how AI can support this interaction by translating
selected sign-language input into text and by providing complementary
communication features in one desktop application.

## 3. Main Application Features

The desktop application is built with Python and PySide6. Its
planned/current feature areas include:

-   **Sign-to-Text:** Uses a camera/video input and a trained
    recognition model to predict Arabic sign words.
-   **Speech-to-Text:** Uses Whisper-based speech recognition to convert
    spoken input into text.
-   **Text-to-Sign:** Presents sign output through an avatar-based
    feature.
-   **Video Dictionary:** Provides a way to browse sign-language
    vocabulary.
-   **Conversation:** Brings communication features together in a
    conversation-oriented interface.
-   **Emergency:** Provides an interface for emergency-related
    communication.
-   **About:** Displays information about the application.

Feature availability and runtime behavior should be verified against the
final application build before making claims that every feature is fully
operational.

## 4. Dataset

The main sign-recognition experiments use **KArSL-502**, a word-level
Arabic Sign Language dataset with 502 classes.

  Dataset item             Value
  --------------------- --------
  Sign classes               502
  Training recordings     63,469
  Test recordings         12,046
  Total recordings        75,515
  Signer/part groups           3

The three dataset parts are treated as signer groups for
Leave-One-Signer-Out (LOSO) evaluation:

  Part     Training recordings   Test recordings
  ------ --------------------- -----------------
  01                    21,088             4,024
  02                    21,300             4,016
  03                    21,081             4,006

The extracted keypoint samples have the form `(T, 184, 4)`. The model
input is prepared as 50 frames × 736 values, corresponding to 184
landmarks with four values per landmark.

## 5. Deep Learning Approach

The main recognition model is an **ST-Transformer (Spatial-Temporal
Transformer)** architecture adapted for the project's keypoint
representation.

-   The model is trained for this project; pretrained model weights are
    not used for the reported final experiments.
-   Input features represent pose, face, and both hands.
-   Variable-length sequences are sampled to a fixed length of 50
    frames.
-   The output layer predicts one of 502 sign classes.
-   The model contains approximately 1.76 million parameters.

### Evaluation protocol

The final evaluation uses **3-fold Leave-One-Signer-Out (LOSO)**:

1.  Train using two signer/part groups.
2.  Hold out the remaining group for evaluation.
3.  Repeat until each group has been held out once.
4.  Train three random-seed runs per fold, giving nine trained models in
    total.

This protocol is intended to test generalization to a signer group not
used for training, which is more demanding than a random recording-level
split.

### Final deep-learning results

  -----------------------------------------------------------------------
  Held-out fold      Top-1 accuracy     Top-5 accuracy           Macro F1
  -------------- ------------------ ------------------ ------------------
  Fold 1                     82.70%             95.55%             80.71%

  Fold 2                     74.75%             91.68%             72.70%

  Fold 3                     82.65%             94.86%             80.55%

  **Mean ± std**  **80.04 ± 4.58%**  **94.03 ± 2.06%**  **77.99 ± 4.58%**
  -----------------------------------------------------------------------

Top-1 accuracy measures whether the highest-scoring predicted class is
correct. Top-5 accuracy measures whether the correct class appears among
the five highest-scoring predictions. Macro F1 averages the F1 score
across classes, giving each class equal weight.

## 6. Classical Baselines

Classical machine-learning baselines were evaluated separately using the
same three-fold LOSO structure. Their feature representation differs
from the deep-learning model:

-   Hands-only landmarks
-   8 sampled frames
-   x/y coordinates
-   Wrist-relative and scaled features
-   672 features per recording

Therefore, the baseline results are useful as a reference, but the
feature pipelines are not identical.

  -----------------------------------------------------------------------
  Baseline               Mean Top-1         Mean Top-5      Mean Macro F1
  -------------- ------------------ ------------------ ------------------
  Linear SVM          33.33 ± 7.12%      53.06 ± 7.34%      30.22 ± 6.47%

  kNN (k=5,           43.20 ± 4.99%      56.06 ± 5.08%      40.29 ± 4.91%
  cosine)                                              

  Random Forest       51.49 ± 6.72%      74.99 ± 5.53%      48.37 ± 6.28%
  (100 trees)                                          
  -----------------------------------------------------------------------

Random Forest was the strongest of the listed classical baselines. The
deep-learning and classical results should be compared with the
difference in feature representation clearly stated.

## 7. Exploratory Data Analysis

The EDA package includes:

-   `dataset_counts`: recording counts across dataset groups and splits.
-   `summary_statistics`: numerical summaries of extracted keypoint
    data.
-   `fig1_recordings_per_signer`: recording distribution by signer/part.
-   `fig2_sequence_length`: sequence-length distribution.
-   `fig3_missing_parts`: missing landmark-part analysis.
-   `fig4_hand_outliers`: hand-landmark outlier analysis.

Important interpretation note: some feature-level EDA statistics were
calculated on a sample of classes/recordings rather than every
recording. Such statistics should be labelled as sampled estimates.
Dataset split counts, by contrast, represent the complete split counts
listed above.

## 8. Technology Stack

Known technologies used in the project include:

-   **Python** --- main application and ML implementation language.
-   **PySide6 / Qt** --- native desktop graphical interface.
-   **PyTorch** --- deep-learning model training and inference.
-   **MediaPipe** --- extraction of pose, face, and hand landmarks.
-   **OpenCV** --- camera/video processing.
-   **Whisper / faster-whisper integration** --- speech-to-text feature.
-   **NumPy and Pandas** --- numerical processing and experiment data
    handling.

Exact library versions and final deployment requirements should be
documented from the final working environment.

## 9. Current Limitations and Honest Reporting

-   Offline dataset performance does not guarantee equivalent live
    webcam accuracy.
-   Live testing has been limited and should not be presented as a
    comprehensive real-world evaluation.
-   The dataset contains three signer/part groups; broader signer
    diversity would provide stronger evidence of generalization.
-   Missing landmark detections are represented in the extracted data;
    they are not necessarily equivalent to true zero-valued body
    coordinates.
-   Outlier values were retained in the current data pipeline rather
    than universally clipped or removed.
-   Some classes may have relatively few test examples, so per-class
    scores should be interpreted cautiously.
-   Classical baselines use a different feature representation from the
    ST-Transformer.
-   Older experimental results in the project folders may use different
    splits, features, or evaluation protocols. They must not be mixed
    with the final LOSO results unless their methodology is verified.

## 10. Recommended Project Description

> SignBridge is an AI-powered desktop prototype for supporting
> communication between Arabic Sign Language users and non-signers. Its
> main recognition system uses a project-trained Spatial-Temporal
> Transformer to classify 502 word-level signs from pose, face, and hand
> keypoints extracted from video. The model was evaluated using
> three-fold Leave-One-Signer-Out testing, achieving a mean Top-1
> accuracy of 80.04% and a mean Macro F1 of 77.99%. The desktop
> application also brings together complementary communication features
> such as speech-to-text, text-to-sign, and a sign video dictionary.

------------------------------------------------------------------------

**Document note:** This overview consolidates the project information
and final metrics currently available. Before submission or public
release, verify application feature status, exact software versions, and
any additional claims against the final code and experiment artifacts.
