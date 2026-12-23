"""T1597: recount of T123, both barline readings, one toggle per unstated step.
Usage: t1597_recount.py CHANT_CSV OUT_DIR"""
import collections
import csv
import ctypes
import json
import math
import random
import re
import sys
from pathlib import Path

GENRES = ("genre_h", "genre_a", "genre_r")
REPS = 200
RANK = {"": 0, "bar": 1, "sys": 2, "page": 3, "gap": 4}
BASE = {"barline": "text", "within": "nomark", "braces": "delete", "minwords": 8,
        "hyphen": "join", "across": "any", "na": 200, "melody": "marks"}
VARIANTS = {
    "stated": {},
    "code": {"barline": "melody"},
    "stated_within_no_text_bar": {"within": "nobar"},
    "stated_across_unmarked_or_bar": {"across": "nostronger"},
    "stated_keep_braces": {"braces": "keep"},
    "stated_min1": {"minwords": 1},
    "stated_split_hyphen": {"hyphen": "split"},
    "code_keep_braces": {"barline": "melody", "braces": "keep"},
    "code_min1": {"barline": "melody", "minwords": 1},
    "code_split_hyphen": {"barline": "melody", "hyphen": "split"},
    "code_no_na": {"barline": "melody", "na": 2},
    "stated_blind_melody_split": {"melody": "dashes", "within": "nobar"},
}


def below_normal():
    if sys.platform == "win32":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def melody_marks(vol):
    """The mark before each sung word: the strongest of bar, staff, page or gap since the last one."""
    s = re.sub(r"^1", "", vol).replace("77", " P ").replace("7", " S ")
    s = re.sub(r"[345]", " B ", s).replace("6", " G ")
    s = re.sub(r"[iIwxyzWXYZ0128]", "", s)
    marks, pending, sung = [], "", False
    for tok in re.findall(r" [PSBG] |[9a-sA-S]+|-+", s) + ["---"]:
        is_mark = tok[0] == " "
        if is_mark or (tok[0] == "-" and len(tok) >= 3):
            if sung:
                marks.append(pending)
                pending, sung = "", False
            if is_mark:
                new = {"P": "page", "S": "sys", "B": "bar", "G": "gap"}[tok[1]]
                pending = max(pending, new, key=RANK.get)
        elif tok[0] != "-":
            sung = True
    return marks


def melody_groups(vol):
    """The blind pass's B3 words: groups between ---, barline groups dropped."""
    return [""] * sum(1 for g in vol.split("---") if g.strip("-") not in ("", "1", "3", "4"))


def text_words(text, braces, hyphen):
    """Words and whether a text barline precedes each."""
    t = text.lower()
    t = re.sub(r"\{[^}]*\}", " ", t) if braces == "delete" else t.replace("{", "").replace("}", "")
    t = re.sub(r"[~#]", " ", t).replace("-", "" if hyphen == "join" else " ")
    words, barred, pending = [], [], False
    for i, part in enumerate(t.split("|")):
        pending = pending or i > 0
        for w in re.findall(r"[a-z]+", part):
            words.append(w)
            barred.append(pending)
            pending = False
    return words, barred


def read_rows(path):
    csv.field_size_limit(10 ** 8)
    with open(path, encoding="utf-8") as f:
        return [(r["genre_id"], r["full_text_manuscript"], r["volpiano"], r["id"])
                for r in csv.DictReader(f) if r["volpiano"] and r["full_text_manuscript"]]


def build(rows, marks, o):
    across = collections.defaultdict(list)
    within = collections.defaultdict(list)
    chants = collections.Counter()
    for (genre, text, vol, _), mk in zip(rows, marks):
        if o["melody"] == "dashes":
            mk = melody_groups(vol)
        words, barred = text_words(text, o["braces"], o["hyphen"])
        if len(words) < o["minwords"] or len(words) != len(mk):
            continue
        keys = (genre, "all") if genre in GENRES else ("all",)
        for key in keys:
            chants[key] += 1
        for i in range(1, len(words)):
            pair = (words[i - 1][-1], words[i][0])
            if o["barline"] == "melody":
                is_across, is_within = mk[i] == "bar", mk[i] == ""
            else:
                is_across = barred[i] and (o["across"] == "any" or mk[i] in ("", "bar"))
                is_within = not barred[i] and (o["within"] == "nobar" or mk[i] == "")
            for key in keys:
                if is_across:
                    across[key].append(pair)
                elif is_within:
                    within[key].append(pair)
    return chants, across, within


def mutual_info(pairs):
    n = len(pairs)
    left = collections.Counter(a for a, _ in pairs)
    right = collections.Counter(b for _, b in pairs)
    joint = collections.Counter(pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in joint.items())


def excess(pairs, seeds):
    xs = [a for a, _ in pairs]
    base = 0
    for s in seeds:
        ys = [b for _, b in pairs]
        random.Random(s).shuffle(ys)
        base += mutual_info(list(zip(xs, ys)))
    return mutual_info(pairs) - base / len(seeds)


def kept(a, w, sample_seed, seeds):
    sub = random.Random(sample_seed).sample(w, min(len(a), len(w)))
    ea, ew = excess(a, seeds), excess(sub, seeds)
    return ea, ew, 100 * ea / ew if abs(ew) > 1e-12 else None


def replicates(a, w):
    vals = [kept(a, w, 1000 + r, range(10000 + 5 * r, 10005 + 5 * r))[2] for r in range(REPS)]
    mean = sum(vals) / REPS
    sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / (REPS - 1))
    s = sorted(vals)
    return {"mean": mean, "sd": sd, "p025": s[4], "median": (s[99] + s[100]) / 2, "p975": s[195],
            "share_at_least_80": sum(v >= 80 for v in vals) / REPS}


def main():
    below_normal()
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rows = read_rows(sys.argv[1])
    marks = [melody_marks(r[2]) for r in rows]
    result = {}
    for name, change in VARIANTS.items():
        o = {**BASE, **change}
        chants, across, within = build(rows, marks, o)
        res = {}
        for g in GENRES + ("all",):
            a, w = across[g], within[g]
            row = {"chants": chants[g], "pairs": len(a), "within": len(w), "kept": None}
            if len(a) >= o["na"]:
                row["excess_across"], row["excess_within"], row["kept"] = kept(a, w, 1, range(5))
            elif a:
                row["kept_below_threshold"] = kept(a, w, 1, range(5))[2]
            if name in ("stated", "code") and g in GENRES and len(a) >= o["na"]:
                row["replicates"] = replicates(a, w)
            res[g] = row
        result[name] = res
    (out / "recount.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n",
                                      encoding="utf-8", newline="\n")
    for name, res in result.items():
        print(name)
        for g, row in res.items():
            print("  ", g, json.dumps({k: (round(v, 2) if isinstance(v, float) else v)
                                        for k, v in row.items() if not k.startswith("excess")}))


if __name__ == "__main__":
    main()
