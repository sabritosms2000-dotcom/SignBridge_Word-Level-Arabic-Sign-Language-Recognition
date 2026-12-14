import json
from pathlib import Path

SITE = Path("site")
(SITE / "sigml").mkdir(parents=True, exist_ok=True)

# hand shapes
ONE = "finger2"
TWO = "finger23"
THREE = "finger2345 thumbacrossmod pinky fingerbendmod"
FOUR = "finger2345 thumbacrossmod"
FIVE = "flathand"
SIX = "fist thumboutmod"
SEVEN = "finger2 thumboutmod"
EIGHT = "finger23spread thumboutmod"
NINE = "finger2345 thumboutmod"
Y = "fist thumboutmod pinky fingerstraightmod"


def pose(shape, d="u", palm="u", loc="shouldertop"):
    tags = shape.split() + ["extfinger" + d, "palm" + palm, loc]
    return "".join(f"<ham{t}/>" for t in tags)


S = {}
S[1] = [pose("pinchall", palm="l")]

# 1-9 , tens (move down) , hundreds (bend twice)
nums = [(ONE, "u"), (TWO, "u"), (THREE, "u"), (FOUR, "u"), (FIVE, "u"),
        (SIX, "l"), (SEVEN, "d"), (EIGHT, "d"), (NINE, "d")]
for i, (shape, palm) in enumerate(nums):
    S[2 + i] = [pose(shape, palm=palm)]
for i, (shape, palm) in enumerate([(ONE, "u")] + nums[1:]):
    S[11 + i] = [pose(shape, palm=palm), pose(shape, "l", "u", "stomach")]
for i, (shape, palm) in enumerate(nums):
    a = pose(shape, palm=palm)
    b = pose(shape + " fingerbendmod", palm=palm)
    S[20 + i] = [a, b, a, b, a]

S[29] = [pose("pinchall", "ul", "l")]
S[30] = [pose("flathand", "l", "d", "chest")]
S[31] = ["<hamsymmlr/>" + pose("flathand", "ol", "d", "chest")]

# letters
S[32] = [pose(SIX, palm="l")]
S[33] = [pose(ONE, palm="d")]
S[34] = [pose(TWO, palm="d")]
S[35] = [pose(THREE, palm="d")]
S[36] = [pose("ceeall", "l", "l")]
S[37] = [pose("flathand fingerbendmod", "ul", "l")]
S[38] = [pose("flathand fingerbendmod", "l", "d")]
S[39] = [pose("cee12", "l", "l")]
S[40] = [pose("cee12", "ul", "l")]
S[41] = [pose("finger2 fingerbendmod", "ul", "d")]
S[42] = [pose("finger23 fingerbendmod", "ul", "d")]
S[43] = [pose("flathand thumboutmod", palm="d")]
S[44] = [pose(NINE, palm="d")]
S[45] = [pose("fist", palm="d")]
S[46] = [pose(SIX, palm="u")]
S[47] = [pose("finger2 thumbacrossmod", "ul", "d")]
S[48] = [pose("finger23 middlefinger fingerbendmod", palm="d")]
S[49] = [pose("finger23spread", "l", "d")]
S[50] = [pose("finger23 thumboutmod", "l", "l")]
S[51] = [pose("pinch12", palm="l")]
S[52] = [pose("pinchall", palm="d")]
S[53] = [pose("flathand thumbacrossmod", palm="d")]
S[54] = [pose(SEVEN, palm="u")]
S[55] = [pose("fist pinky fingerstraightmod", palm="d")]
S[56] = [pose("pinch12open", palm="d")]
S[57] = [pose("pinchall", palm="l")]
S[58] = [pose(SIX, "l", "u")]
S[59] = [pose(Y, "ul", "u")]
S[60] = [pose("finger23spread", palm="d")]
S[61] = [pose(SIX, palm="l"), pose(SIX, "ol", "l"), pose(SIX, palm="l")]
S[62] = [pose(SIX, "ul", "u"), pose(SIX, "l", "u"), pose(SIX, "ul", "u")]
S[63] = [pose(Y, palm="d"), pose(Y, "l", "u"), pose(Y, palm="d")]
S[64] = [pose(SEVEN, "ul", "u"), pose(SEVEN, palm="d"), pose(SEVEN, "ul", "u")]
S[65] = [pose(ONE, palm="l"), pose(ONE + " fingerbendmod", palm="l")] * 2
S[66] = [pose(SIX, "l", "dr", "chest")]
S[67] = [pose(SIX, palm="l", loc="head"), pose(SIX, palm="l")]
S[68] = [pose(Y, palm="d"), pose(Y, palm="d", loc="chest")]
S[69] = [pose("finger2 thumbacrossmod pinky fingerstraightmod", palm="d")]
S[70] = [pose(EIGHT, palm="d")]

label_map = json.loads((SITE / "label_map.json").read_text(encoding="utf-8"))
for n, poses in S.items():
    body = "".join(
        f'<hns_sign gloss="s{n}"><hamnosys_nonmanual></hamnosys_nonmanual>'
        f"<hamnosys_manual>{p}</hamnosys_manual></hns_sign>" for p in poses)
    (SITE / "sigml" / f"{n:04d}.sigml").write_text(f"<sigml>{body}</sigml>", encoding="utf-8")
    label_map[str(n)]["sigml"] = f"sigml/{n:04d}.sigml"
(SITE / "label_map.json").write_text(json.dumps(label_map, ensure_ascii=False), encoding="utf-8")
print("made", len(S), "signs")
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