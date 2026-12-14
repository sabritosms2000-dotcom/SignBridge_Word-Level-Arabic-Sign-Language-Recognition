import py7zr
from collections import Counter
from pathlib import PurePosixPath

with py7zr.SevenZipFile(r"D:\AI PROJECT\googledrivecon\batches\0171-0190.7z") as z:
    names = z.getnames()

print(len(names), "entries")
print(Counter(PurePosixPath(n).suffix.lower() for n in names))
print(Counter(len(PurePosixPath(n).parts) for n in names))
for n in names[:10]:
    print(n)
for n in [x for x in names if "." in x][:5]:
    print(n)