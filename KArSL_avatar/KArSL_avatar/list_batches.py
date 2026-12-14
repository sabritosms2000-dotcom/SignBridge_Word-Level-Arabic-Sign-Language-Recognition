from get_batch import connect

files_api = connect().files()
ALL = dict(supportsAllDrives=True, includeItemsFromAllDrives=True)

found = files_api.list(q="name = '0071-0170.7z'", fields="files(parents)", **ALL).execute()["files"]
parents = found[0].get("parents") if found else None
query = f"'{parents[0]}' in parents" if parents else "trashed = false"

files, token = [], None
while True:
    res = files_api.list(q=query, fields="nextPageToken, files(name,size)",
                         pageSize=1000, pageToken=token, **ALL).execute()
    files += [f for f in res["files"] if f["name"].endswith(".7z")]
    token = res.get("nextPageToken")
    if not token:
        break

for f in sorted(files, key=lambda x: x["name"]):
    print(f["name"], round(int(f["size"]) / 1e9, 2), "GB")