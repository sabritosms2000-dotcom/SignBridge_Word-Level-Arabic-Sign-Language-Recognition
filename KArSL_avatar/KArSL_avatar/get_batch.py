"""Download one batch archive from Drive and keep a few videos per sign.
   python get_batch.py 0171-0190.7z             (4 samples for every sign)
   python get_batch.py 0171-0190.7z 175 180     (15 samples for these signs only)
Works with archives that hold mp4 videos or folders of jpg frames.
"""
import re
import socket
import time
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import py7zr
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# ---- paths (same folder as the notebook) ----
ROOT = Path(r"D:\AI PROJECT\googledrivecon")
SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
FOLDER_ID = "19Oe4mV-BPiYvlPzUNRJpnwSn5ogFUp3W"
PER_SIGN = 4                       # samples kept per sign
PER_WEAK_SIGN = 15                 # samples for signs named on the command line
FPS = 30                           # assumed: the JPG frames carry no fps
# ---------------------------------------------


def connect():
    token, secret = ROOT / "token.json", ROOT / "credentials.json"
    creds = None
    if token.exists():
        creds = Credentials.from_authorized_user_file(str(token), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            creds = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES).run_local_server(port=0)
        token.write_text(creds.to_json())
    return build("drive", "v3", credentials=creds)


def download(service, name, target):
    res = service.files().list(q=f"name = '{name}' and '{FOLDER_ID}' in parents",
                               fields="files(id,name,size)",
                               supportsAllDrives=True, includeItemsFromAllDrives=True).execute()
    if not res["files"]:
        sys.exit(f"{name} not found on Drive")
    f = res["files"][0]
    size = int(f.get("size", 0))
    print(f"{name}: {size / 1e9:.2f} GB")
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")   # renamed only when complete

    have = part.stat().st_size if part.exists() else 0
    if size and have >= size:                         # already fully downloaded
        part.replace(target)
        print("download completed (from .part)")
        return
    if have:
        print(f"resuming from {have / 1e9:.2f} GB")

    with open(part, "ab") as fh:
        dl = MediaIoBaseDownload(fh, service.files().get_media(fileId=f["id"], supportsAllDrives=True),
                                 chunksize=50 * 1024 * 1024)
        dl._progress = have                           # continue where the .part stopped
        done, fails = False, 0
        while not done:
            try:
                status, done = dl.next_chunk(num_retries=5)
                fails = 0
                if status:
                    print(f"download {int(status.progress() * 100)}%   ", end="\r")
            except (TimeoutError, socket.timeout, ConnectionError, OSError) as e:
                fails += 1
                if fails > 20:
                    raise
                print(f"\nnetwork error, retry {fails}/20: {e}")
                time.sleep(min(10 * fails, 120))
    part.replace(target)
    print("\ndownload completed")


def pick(names, only):
    """Group files by sample (one mp4, or one folder of jpgs) and keep a few per sign."""
    samples = defaultdict(list)
    for n in names:
        m = re.search(r"(?:^|/)(\d{4})/([^/]+?)(?:\.mp4|/[^/]+\.jpg)$", n, re.I)
        if m and (not only or m[1] in only):
            samples[(m[1], m[2])].append(n)

    limit = PER_WEAK_SIGN if only else PER_SIGN
    kept, count = {}, Counter()
    for sign, sample in sorted(samples):
        if count[sign] < limit:
            count[sign] += 1
            kept[(sign, sample)] = sorted(samples[(sign, sample)])
    return kept, count


def make_video(src, frames, dst):
    """Join the frames of one sample into an mp4."""
    first = cv2.imread(str(src / frames[0]))
    if first is None:
        sys.exit(f"bad frame: {frames[0]}")
    h, w = first.shape[:2]
    writer = cv2.VideoWriter(str(dst), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (w, h))
    if not writer.isOpened():
        sys.exit(f"cannot write {dst}")
    for f in frames:
        img = cv2.imread(str(src / f))
        if img is None:
            sys.exit(f"bad frame: {f}")
        writer.write(img)
    writer.release()


def unpack(archive, out, only):
    with py7zr.SevenZipFile(archive) as z:
        kept, count = pick(z.getnames(), only)
    if not kept:
        sys.exit("no videos or frames matched")

    targets = {n for files in kept.values() for n in files}
    print(f"unpacking {len(kept)} samples for {len(count)} signs")
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:  # deleted afterwards
        with py7zr.SevenZipFile(archive) as z:
            z.extract(path=tmp, targets=targets)
        print("saving videos...")
        for (sign, sample), files in kept.items():
            dst = out / sign / f"{sample}.mp4"
            dst.parent.mkdir(parents=True, exist_ok=True)
            if files[0].lower().endswith(".mp4"):
                (Path(tmp) / files[0]).replace(dst)
            else:
                make_video(Path(tmp), files, dst)
    print("videos saved to", out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python get_batch.py 0171-0190.7z [sign numbers]")
    name = sys.argv[1]
    only = {f"{int(a):04d}" for a in sys.argv[2:]}
    target = ROOT / "batches" / name
    if not target.exists():
        download(connect(), name, target)
    unpack(target, ROOT / "batches" / "extracted", only)
    first, last = (int(x) for x in name.split(".")[0].split("-"))
    print(f"now run:  python extract_batch.py {first} {last}")