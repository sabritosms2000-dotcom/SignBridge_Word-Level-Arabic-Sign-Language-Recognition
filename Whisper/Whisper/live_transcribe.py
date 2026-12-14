"""
Live speech-to-text from the microphone using faster-whisper.

Speak -> when you pause, the sentence is transcribed and printed,
and also saved to transcript.txt.

Usage:
    python live_transcribe.py                      # auto language, small model, CPU
    python live_transcribe.py --lang ar            # Arabic only
    python live_transcribe.py --model medium --device cuda   # if you have an NVIDIA GPU
"""

import argparse
import queue
import sys
import threading
import time
from collections import deque

import numpy as np
import sounddevice as sd

SAMPLE_RATE = 16000          # Whisper expects 16 kHz mono
BLOCK_MS = 30                # size of each mic chunk
BLOCK = int(SAMPLE_RATE * BLOCK_MS / 1000)
PRE_ROLL_BLOCKS = 10         # keep ~300 ms before speech so the first word isn't cut
MAX_SEGMENT_SEC = 20         # force transcription if someone talks non-stop


def _transcribe_audio(model, audio, lang, prompt=None, debug=False):
    if debug:
        print(f"  ⏳ processing {len(audio)/SAMPLE_RATE:.1f}s of audio...", flush=True)
    segments, info = model.transcribe(
        audio,
        language=lang,
        initial_prompt=prompt,
        beam_size=5,
        vad_filter=True,
        condition_on_previous_text=False,
    )
    kept = []
    for segment in segments:
        accepted = segment.no_speech_prob < 0.6 and segment.avg_logprob > -1.0
        if debug:
            mark = "✓" if accepted else "✗ dropped"
            print(f"  {mark} no_speech={segment.no_speech_prob:.2f} "
                  f"logprob={segment.avg_logprob:.2f} | {segment.text.strip()}", flush=True)
        if accepted:
            kept.append(segment.text.strip())
    return " ".join(kept).strip(), info.language


class WhisperTranscriber:
    def __init__(self, model_size="small", device="cpu", compute_type="int8"):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self._model = None
        self.language = None

    def load_model(self):
        if self._model is None:
            from faster_whisper import WhisperModel
            self._model = WhisperModel(
                self.model_size, device=self.device, compute_type=self.compute_type
            )
        return self._model

    def transcribe_audio(self, audio, lang="ar", prompt=None, debug=False):
        text, self.language = _transcribe_audio(
            self.load_model(), audio, lang, prompt=prompt, debug=debug
        )
        return text


def parse_args():
    p = argparse.ArgumentParser(description="Live Whisper transcription")
    p.add_argument("--model", default="small",
                   help="tiny / base / small / medium / large-v3")
    p.add_argument("--lang", default=None,
                   help="ar, en, ... (leave empty for auto-detect)")
    p.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    p.add_argument("--threshold", type=float, default=0.01,
                   help="mic loudness that counts as speech (raise it if noisy)")
    p.add_argument("--silence", type=float, default=0.8,
                   help="seconds of silence that end a sentence")
    p.add_argument("--prompt", default=None,
                   help="context text that steers style/dialect, e.g. Egyptian Arabic words")
    p.add_argument("--out", default="transcript.txt")
    p.add_argument("--debug", action="store_true",
                   help="show mic level and why sentences are kept/dropped")
    p.add_argument("--list-mics", action="store_true",
                   help="print available microphones and exit")
    p.add_argument("--mic", type=int, default=None, help="microphone index")
    return p.parse_args()


def transcribe(model, audio, lang, out_path, prompt=None, debug=False):
    text, detected_language = _transcribe_audio(
        model, audio, lang, prompt=prompt, debug=debug
    )
    if not text:
        if debug:
            print("  (nothing kept)", flush=True)
        return ""
    stamp = time.strftime("%H:%M:%S")
    line = f"[{stamp}] ({detected_language}) {text}"
    print(line, flush=True)
    with open(out_path, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return text


def record_microphone(transcriber, stop_event, on_text, on_status=None, *,
                      lang="ar", prompt=None, threshold=0.01, silence=0.8,
                      mic=None, debug=False, process_pending=True):
    audio_queue = queue.Queue()

    def on_audio(indata, frames, t, status):
        if status:
            print(status, file=sys.stderr)
        audio_queue.put(indata[:, 0].copy())

    pre_roll = deque(maxlen=PRE_ROLL_BLOCKS)
    buf = []
    speaking = False
    silent_for = 0.0
    block_sec = BLOCK_MS / 1000
    transcribed_count = 0

    def consume(block):
        nonlocal speaking, silent_for, transcribed_count
        rms = float(np.sqrt(np.mean(block ** 2)))
        if debug and rms > threshold and not speaking:
            print(f"  🔊 speech started (level {rms:.3f})", flush=True)

        if rms > threshold:
            if not speaking:
                buf.extend(pre_roll)
                speaking = True
            buf.append(block)
            silent_for = 0.0
        elif speaking:
            buf.append(block)
            silent_for += block_sec
        else:
            pre_roll.append(block)
            return

        seg_len = len(buf) * block_sec
        if silent_for >= silence or seg_len >= MAX_SEGMENT_SEC:
            audio = np.concatenate(buf)
            buf.clear()
            speaking, silent_for = False, 0.0
            pre_roll.clear()
            if len(audio) > SAMPLE_RATE * 0.4:
                text = transcriber.transcribe_audio(
                    audio, lang=lang, prompt=prompt, debug=debug
                )
                if text:
                    on_text(text)
                    transcribed_count += 1

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32",
                        blocksize=BLOCK, device=mic, callback=on_audio):
        if on_status:
            on_status("أستمع... اضغط إيقاف عند الانتهاء.")
        while not stop_event.is_set():
            try:
                block = audio_queue.get(timeout=0.05)
            except queue.Empty:
                continue
            consume(block)

    if process_pending:
        while True:
            try:
                consume(audio_queue.get_nowait())
            except queue.Empty:
                break
        if buf:
            audio = np.concatenate(buf)
            if len(audio) > SAMPLE_RATE * 0.4:
                text = transcriber.transcribe_audio(
                    audio, lang=lang, prompt=prompt, debug=debug
                )
                if text:
                    on_text(text)
                    transcribed_count += 1

    return transcribed_count


def main():
    args = parse_args()

    # Arabic output on Windows terminals
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    if args.list_mics:
        print(sd.query_devices())
        return

    compute_type = "float16" if args.device == "cuda" else "int8"
    print(f"Loading model '{args.model}' on {args.device} ({compute_type})...")
    transcriber = WhisperTranscriber(args.model, args.device, compute_type)
    transcriber.load_model()
    stop_event = threading.Event()

    def on_text(text):
        stamp = time.strftime("%H:%M:%S")
        line = f"[{stamp}] ({transcriber.language or args.lang or 'auto'}) {text}"
        print(line, flush=True)
        with open(args.out, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    print("🎙️  Speak now... (Ctrl+C to stop)\n")
    try:
        record_microphone(
            transcriber,
            stop_event,
            on_text,
            lang=args.lang,
            prompt=args.prompt,
            threshold=args.threshold,
            silence=args.silence,
            mic=args.mic,
            debug=args.debug,
        )
    except KeyboardInterrupt:
        stop_event.set()
        print(f"\nStopped. Transcript saved to {args.out}")


if __name__ == "__main__":
    main()