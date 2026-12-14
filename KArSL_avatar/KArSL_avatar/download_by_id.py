import sys
import time
from pathlib import Path

exec(open(Path(__file__).parent / "get_batch.py", encoding="utf-8").read().split("if __name__")[0])

file_id, name = sys.argv[1], sys.argv[2]
s = connect()
size = int(s.files().get(fileId=file_id, fields="size", supportsAllDrives=True).execute()["size"])
target = ROOT / "batches" / name
target.parent.mkdir(parents=True, exist_ok=True)
print(f"{name}: {size / 1e9:.2f} GB")
if not (target.exists() and target.stat().st_size == size):
    with open(target, "wb") as fh:
        dl = MediaIoBaseDownload(fh, s.files().get_media(fileId=file_id, supportsAllDrives=True),
                                 chunksize=10 * 1024 * 1024)
        done, fails = False, 0
        while not done:
            try:
                status, done = dl.next_chunk(num_retries=5)
                fails = 0
                if status:
                    print(f"download {int(status.progress() * 100)}%", end="\r")
            except (TimeoutError, OSError) as e:
                fails += 1
                print(f"\nconnection problem ({fails}/30), retrying...")
                if fails >= 30:
                    raise
                time.sleep(5)
    print("\ndownload completed")
unpack(target, ROOT / "batches" / "extracted")
print("now run:  python extract_batch.py 71 170")