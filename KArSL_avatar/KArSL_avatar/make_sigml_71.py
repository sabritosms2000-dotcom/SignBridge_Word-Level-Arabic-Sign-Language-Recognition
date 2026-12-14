import json
from pathlib import Path

SITE = Path("site")
(SITE / "sigml").mkdir(parents=True, exist_ok=True)

SKIP = set()      # حطي هنا أرقام الإشارات اللي عايزاها ترجع هيكل، مثلاً {71, 90}

ONE = "finger2"
FIST = "fist"
C12 = "cee12"
PINCH = "pinch12open"
CEE = "ceeall"
CURVED = "finger2345 thumboutmod fingerbendmod"
SPREAD = "finger2345 thumboutmod"


def pose(shape, d="u", palm="u", loc="shouldertop"):
    tags = shape.split() + ["extfinger" + d, "palm" + palm, loc]
    return "".join(f"<ham{t}/>" for t in tags)


def both(*args):          # الإيدين نفس الحركة
    return "<hamsymmlr/>" + pose(*args)


S = {}
S[71] = [both(C12, "u", "l", "chest"), both(C12, "ul", "d", "chest")]
S[72] = [pose(ONE, "ul", "l", "forehead"), both(CURVED, "uo", "l", "chest")]
S[73] = [pose(PINCH, "l", "l", "stomach"), pose(PINCH, "ol", "l", "chin")]
S[74] = [both(CURVED, "o", "l", "chest"), both(CURVED, "l", "l", "chest")]
S[75] = [pose(FIST, "ul", "l", "nose"), pose(FIST, "l", "l", "chest")]
S[76] = [pose(PINCH, "ul", "l", "neck"), pose(FIST, "ul", "l", "chest")]
S[77] = [both(CURVED, "l", "l", "chest"), both(CURVED, "l", "l", "stomach")]
S[78] = [both(SPREAD, "l", "l", "chest"), both(SPREAD, "ol", "l", "chest"),
         both(SPREAD, "l", "l", "chest")]
S[79] = [both("flathand", "l", "d", "stomach")]
S[80] = [pose(ONE, "ul", "l", "eyes"), pose(ONE, "ul", "l", "chin"),
         pose(ONE, "ul", "l", "eyes")]
S[81] = [pose(ONE, "dl", "l", "forehead"), pose(ONE, "dl", "l", "chin")]
S[82] = [pose(CURVED, "dl", "l", "stomach"), pose(CURVED, "l", "l", "stomach")]
S[83] = [pose(PINCH, "dl", "d", "stomach"), pose(PINCH, "d", "d", "belowstomach")]
S[84] = [pose(FIST, "l", "d", "stomach"), pose(FIST, "ul", "d")]
S[85] = [pose(ONE, "l", "d", "stomach"), pose(ONE, "ol", "d", "stomach"),
         pose(C12, "l", "l", "chin")]
S[86] = [pose(C12, "o", "u", "stomach"), pose(C12, "ol", "u", "stomach")]
S[87] = [pose(CURVED, "u", "l", "ear"), pose(CURVED, "u", "l", "head"),
         pose(CURVED, "u", "l", "ear")]
S[88] = [pose(FIST, "l", "l", "chest")]
S[89] = [pose(ONE, "ul", "l", "forehead"), pose(ONE, "ul", "l", "lips"),
         pose(SPREAD, "u", "u", "chin")]
S[90] = [pose(FIST, "u", "d")]

path = SITE / "label_map.json"
label_map = json.loads(path.read_text(encoding="utf-8"))
for n, poses in S.items():
    if n in SKIP:
        label_map[str(n)]["sigml"] = None
        continue
    body = "".join(
        f'<hns_sign gloss="s{n}"><hamnosys_nonmanual></hamnosys_nonmanual>'
        f"<hamnosys_manual>{p}</hamnosys_manual></hns_sign>" for p in poses)
    (SITE / "sigml" / f"{n:04d}.sigml").write_text(f"<sigml>{body}</sigml>", encoding="utf-8")
    label_map[str(n)]["sigml"] = f"sigml/{n:04d}.sigml"
path.write_text(json.dumps(label_map, ensure_ascii=False), encoding="utf-8")
print("made", len(set(S) - SKIP), "signs")