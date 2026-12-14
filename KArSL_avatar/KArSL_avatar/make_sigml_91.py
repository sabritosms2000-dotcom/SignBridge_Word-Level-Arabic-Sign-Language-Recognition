"""SiGML drafts for signs 91-170.   Run from KArSL_avatar:  python make_sigml_91.py"""
import json
from pathlib import Path

SITE = Path("site")

# signs where the second hand does something different: only the main hand is written
PARTIAL = {91, 92, 93, 94, 95, 96, 98, 99, 100, 101, 103, 106, 109, 112, 114, 123, 127,
           129, 130, 136, 137, 138, 139, 140, 144, 147, 158, 167, 168}
SKIP = set()          # signs to keep as skeletons, e.g. {91, 103}  or  PARTIAL

ONE, TWO, FIST = "finger2", "finger23", "fist"
FLAT, FLATT = "flathand", "flathand thumboutmod"
BENT = "flathand fingerbendmod"
SPREAD = "finger2345 thumboutmod"
CURVED = "finger2345 thumboutmod fingerbendmod"
FOUR = "finger2345 thumbacrossmod"
C12, PINCH, CLOSED, CEE = "cee12", "pinch12open", "pinchall", "ceeall"
THUMB, L = "fist thumboutmod", "finger2 thumboutmod"
HOOK, V = "finger2 fingerbendmod", "finger23spread"


def p(shape, d="u", palm="u", loc="shouldertop"):          # one hand
    tags = shape.split() + ["extfinger" + d, "palm" + palm, loc]
    return "".join(f"<ham{t}/>" for t in tags)


def b(*args):                                              # both hands, mirrored
    return "<hamsymmlr/>" + p(*args)


S = {}
S[91] = [b(FLAT, "l", "d", "stomach"), p(CEE, "l", "d", "stomach")]
S[92] = [b(FLATT, "u", "l", "chest"), p(PINCH, "l", "l", "stomach")]
S[93] = [p(FLAT, "l", "d", "chest"), p(FLAT, "l", "d", "stomach"), p(FLAT, "l", "d", "chest")]
S[94] = [p(TWO, "d", "l", "chest"), p(TWO, "d", "l", "stomach")] * 2
S[95] = [b(CURVED, "o", "u", "stomach"), b(CURVED, "uo", "u", "chest"), p(CURVED, "l", "d", "stomach")]
S[96] = [p(CURVED, "l", "d", "chest"), p(CURVED, "o", "d", "stomach")]
S[97] = [p(FIST, "ul", "l", "chest"), p(FIST, "l", "l", "belowstomach"), p(HOOK, "l", "l", "stomach")]
S[98] = [p(FLAT, "l", "d", "chest"), p(FLAT, "l", "u", "stomach"), p(FLAT, "l", "d", "chest")]
S[99] = [b(THUMB, "l", "l", "stomach"), p(FIST, "l", "d", "stomach")]
S[100] = [p(ONE, "u", "u", "chest"), p(FIST, "ul", "l", "head")]
S[101] = [p(FLAT, "l", "u", "stomach"), b(FIST, "ul", "l", "chest")]
S[102] = [b(PINCH, "u", "l", "ear"), p(PINCH, "l", "l", "chest")]
S[103] = [p(FLAT, "u", "l"), p(FLAT, "u", "u", "eyes"), p(FLAT, "u", "d", "nose")]
S[104] = [p(ONE, "l", "l", "chest"), p(ONE, "dl", "d", "lips")]
S[105] = [p(C12, "u", "l", "ear")]
S[106] = [p(FLAT, "r", "u", "stomach"), p(PINCH, "dl", "d", "stomach")]
S[107] = [p(CURVED, "l", "l", "chest"), p(FIST, "l", "l", "chest")]
S[108] = [b(PINCH, "o", "l", "stomach"), b(FIST, "ul", "l", "nose"), b(PINCH, "o", "l", "stomach")]
S[109] = [p(CURVED, "l", "d", "chest"), b(FIST, "ul", "l", "nose")]
S[110] = [b(FIST, "ol", "d", "chest"), b(PINCH, "u", "l"), p(SPREAD, "l", "l", "chest")]
S[111] = [p(HOOK, "ul", "l", "cheek"), p(HOOK, "ul", "l", "lips"), p(THUMB, "u", "l", "underchin")]
S[112] = [p(CURVED, "l", "d", "stomach"), p(CURVED, "dl", "d", "chin")]
S[113] = [p(ONE, "l", "l", "nose"), p(ONE, "l", "l", "shoulders"), p(ONE, "ul", "l", "nose"),
          p(ONE, "l", "l", "shoulders")]
S[114] = [p(CURVED, "l", "d", "chest"), p(CURVED, "l", "d", "stomach"), p(CURVED, "ol", "d", "stomach")]
S[115] = [p(ONE, "ul", "l", "forehead"), p(FOUR, "u", "d")]
S[116] = [p("finger2 pinky fingerstraightmod", "u", "d"), p(FOUR, "u", "d")]
S[117] = [p(BENT, "o", "d"), p(FLAT, "l", "r", "forehead")]
S[118] = [p(CEE, "l", "l", "chest"), p(FLAT, "dl", "l", "belowstomach")]
S[119] = [p(SPREAD, "l", "l", "stomach"), p(FIST, "l", "l", "stomach")]
S[120] = [p(FIST, "l", "l", "chest"), p(FIST, "l", "l", "stomach"), p(FIST, "ol", "l", "stomach")]
S[121] = [p(SPREAD, "ul", "l", "eyes"), p(CLOSED, "ul", "l", "lips"), p(L, "u", "l")]
S[122] = [p(FIST, "ul", "l", "chest"), p(CURVED, "o", "u", "stomach")]
S[123] = [p(PINCH, "dl", "d", "chest"), p(PINCH, "l", "d", "stomach")]
S[124] = [b(FLATT, "l", "l", "chest"), b(FLATT, "do", "l", "belowstomach")]
S[125] = [p(CLOSED, "ul", "l", "head"), p(CLOSED, "u", "l"), p(CLOSED, "ul", "l", "head"),
          p(BENT, "do", "d")]
S[126] = [p(FIST, "ul", "l", "chest"), p(FIST, "l", "l", "chest")]
S[127] = [p(THUMB, "ul", "l", "forehead"), p(THUMB, "l", "l", "stomach")]
S[128] = [p(TWO, "u", "l", "forehead"), p(TWO, "u", "l", "lips"), p(TWO, "u", "l", "chest")]
S[129] = [p(FLAT, "l", "d", "shoulders"), p(CURVED, "l", "d", "shoulders")]
S[130] = [p(PINCH, "l", "d", "chest"), p(PINCH, "dl", "d", "stomach")]
S[131] = [b(CURVED, "ul", "l", "shoulders"), b(CURVED, "l", "l", "stomach"),
          b(CURVED, "ul", "l", "shoulders")]
S[132] = [p(PINCH, "ul", "l", "forehead"), p(PINCH, "ul", "l", "lips"), p(PINCH, "ul", "l", "eyes")]
S[133] = [p(HOOK, "ul", "l", "lips"), p(L, "u", "l", "head")]
S[134] = [p(V, "u", "l"), p(V + " fingerbendmod", "ul", "d", "forehead")]
S[135] = [p(HOOK, "u", "l", "chin")]
S[136] = [b(FIST, "ol", "l", "stomach"), p(FIST, "l", "d", "stomach")]
S[137] = [p(THUMB, "l", "d", "stomach"), p(FLAT, "l", "d", "stomach")]
S[138] = [p(TWO, "d", "l", "chest")]
S[139] = [p(PINCH, "l", "l", "chest"), p(PINCH, "ul", "l", "chest")]
S[140] = [p(FIST, "l", "l", "chest"), p(FIST, "dl", "l", "stomach")]
S[141] = [p(PINCH, "dl", "l", "eyes")]
S[142] = [p(ONE, "ul", "l", "lips"), p(TWO, "o", "d", "stomach")]
S[143] = [p(FLAT, "l", "d", "underchin"), p(FLAT, "l", "d", "lips")]
S[144] = [b(FIST, "l", "d", "stomach"), p(ONE, "l", "l", "chest"), p(ONE, "ol", "d", "stomach")]
S[145] = [p(L, "l", "l", "chest"), p(L, "ul", "l", "forehead"), b(FLATT, "l", "l", "stomach")]
S[146] = [p(ONE, "ul", "l"), p(ONE, "ul", "l", "eyes")]
S[147] = [b(FLAT, "l", "d", "stomach"), b(FIST, "ul", "l", "nose")]
S[148] = [p(CLOSED, "u", "l"), p(FOUR, "u", "d")]
S[149] = [p(FIST, "u", "d"), p(ONE, "u", "d")]
S[150] = [b(FIST, "o", "d", "stomach"), b(SPREAD, "o", "d", "belowstomach")]
S[151] = [b(FLATT, "l", "l", "chest"), b(FLATT, "do", "d", "belowstomach")]
S[152] = [b(FLATT, "l", "l", "chest"), b(FLATT, "do", "d", "stomach"), p(ONE, "ul", "l", "forehead")]
S[153] = [b(THUMB, "o", "l", "stomach"), b(THUMB, "o", "l", "chest"), b(FLATT, "o", "u", "belowstomach")]
S[154] = [b(FLAT, "u", "l", "ear"), b(FLAT, "ul", "u", "eyes")]
S[155] = [p(ONE, "u", "l", "ear"), p(TWO, "ul", "l", "lips")]
S[156] = [b(FIST, "o", "d", "stomach"), b(SPREAD, "o", "d", "belowstomach"), p(SPREAD, "ul", "l", "eyes")]
S[157] = [b(FLATT, "l", "l", "chest"), b(FLATT, "dl", "l", "belowstomach")]
S[158] = [p(PINCH, "dl", "d", "stomach")]
S[159] = [p(SPREAD, "l", "l", "chest"), p(FIST, "u", "l")]
S[160] = [p(CLOSED, "ul", "l", "chin"), p(CLOSED, "ul", "l", "lips")]
S[161] = [p(PINCH, "ul", "l", "head"), p(PINCH, "ul", "l", "eyes")]
S[162] = [p(FLAT, "u", "l"), p(FLAT, "u", "l", "cheek")]
S[163] = [p(THUMB, "ul", "l", "forehead"), p(L, "u", "l", "head")]
S[164] = [p(FLAT, "u", "d"), p(FLAT, "u", "d", "ear")]
S[165] = [p(ONE, "u", "l", "lips")]
S[166] = [p(ONE, "u", "l"), p(ONE, "ul", "l", "nose")]
S[167] = [p(ONE, "l", "l", "chest"), p(ONE, "ul", "l")]
S[168] = [p(TWO, "do", "d", "stomach"), p(TWO, "do", "d", "belowstomach")]
S[169] = [b(FLATT, "l", "l", "chest"), b(FLATT, "o", "l", "chest")]
S[170] = [b(FLATT, "o", "l", "chest"), b(FLATT, "l", "l", "chest")]

assert sorted(S) == list(range(91, 171))

(SITE / "sigml").mkdir(parents=True, exist_ok=True)
path = SITE / "label_map.json"
label_map = json.loads(path.read_text(encoding="utf-8"))
for n, poses in S.items():
    if n in SKIP:
        label_map[str(n)]["sigml"] = None
        continue
    body = "".join(
        f'<hns_sign gloss="s{n}"><hamnosys_nonmanual></hamnosys_nonmanual>'
        f"<hamnosys_manual>{x}</hamnosys_manual></hns_sign>" for x in poses)
    (SITE / "sigml" / f"{n:04d}.sigml").write_text(f"<sigml>{body}</sigml>", encoding="utf-8")
    label_map[str(n)]["sigml"] = f"sigml/{n:04d}.sigml"
path.write_text(json.dumps(label_map, ensure_ascii=False), encoding="utf-8")
print("made", len(set(S) - SKIP), "signs")