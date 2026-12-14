"""Build the 'site' folder from the cloned avatar repo."""
import csv
import json
import shutil
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE / "sign-language-avatar"
SITE = HERE / "site"
SITE.mkdir(exist_ok=True)

# On Windows the repo's symlinks become plain text files, so skip them
shutil.copytree(REPO / "web-simulator", SITE, dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("sigml", "dictionary.json"))
shutil.copytree(REPO / "data" / "sigml", SITE / "sigml", dirs_exist_ok=True)
shutil.copy(REPO / "data" / "dictionary.json", SITE / "dictionary.json")
embed = (REPO / "templates" / "embed.html").read_text(encoding="utf-8")
(SITE / "embed.html").write_text(embed.replace("__ALLOWED_ORIGIN__", "*"), encoding="utf-8")
shutil.copy(HERE / "app.html", SITE / "app.html")

# SignID -> label, and the 3D sign file if the avatar has one (numbers 1-10)
words = "واحد اثنان ثلاثة أربعة خمسة ستة سبعة ثمانية تسعة عشرة".split()
digits = {str(n): w for n, w in enumerate(words, 1)}
label_map = {}
with open(r"D:\AI PROJECT\googledrivecon\dataset_clean.csv", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        word = digits.get(row["English_Label"])
        label_map[row["SignID"]] = {"label": row["Arabic_Label"],
                                    "sigml": f"sigml/{word}.sigml" if word else None}
(SITE / "label_map.json").write_text(json.dumps(label_map, ensure_ascii=False), encoding="utf-8")
print("site is ready")