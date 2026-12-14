import re
import sys
from pathlib import Path

exec(open(Path(__file__).parent / "get_batch.py", encoding="utf-8").read().split("if __name__")[0])

folder_id = re.search(r"folders/([\w-]+)", sys.argv[1]).group(1)
s = connect()
print("account:", s.about().get(fields="user(emailAddress)").execute()["user"]["emailAddress"])
r = s.files().list(q=f"'{folder_id}' in parents", fields="files(id,name,size)",
                   supportsAllDrives=True, includeItemsFromAllDrives=True).execute()
for f in r["files"]:
    print(repr(f["name"]), f.get("size"), f["id"])
print(len(r["files"]), "files")