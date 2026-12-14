from pathlib import Path

exec(open(Path(__file__).parent / "get_batch.py", encoding="utf-8").read().split("if __name__")[0])

s = connect()
me = s.about().get(fields="user(emailAddress)").execute()
print("account:", me["user"]["emailAddress"])

r = s.files().list(
    q="name contains '0071' or name contains '0171' or name contains '0001-'",
    fields="files(id,name,size)", supportsAllDrives=True,
    includeItemsFromAllDrives=True, corpora="allDrives").execute()
for f in r["files"]:
    print(repr(f["name"]), f.get("size"), f["id"])
print(len(r["files"]), "files found")