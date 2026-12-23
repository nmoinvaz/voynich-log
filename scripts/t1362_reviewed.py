"""Recount under the reviewed scripts' conventions, with one-step-back variants and checks.
Usage: t1362_reviewed.py OUTDIR"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ZL = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
BASE = dict(glyphs=True, first_is_mid=True, filter_first=True, t193_max=6, t193_chars=True, min_n=20)
BACK = {
    "glyphs": ("compound glyphs cth ckh cph cfh ch sh count as one", False, "one EVA character per glyph"),
    "first_is_mid": ("mid-line includes the line's first word", False, "neither first nor last"),
    "filter_first": ("unreadable words are dropped before position is set", False, "position set first"),
    "t193_max": ("T193 takes endings of up to 6 EVA characters", 4, "up to 4 characters"),
    "t193_chars": ("T193 measures ending length in EVA characters", False, "in glyphs: up to 6 glyphs"),
    "min_n": ("T193 skips a last-glyph group with under 20 endings on either side", 1, "no minimum"),
}


def lines(c):
    for raw in ZL.read_text(encoding="utf-8").splitlines():
        m = re.match(r"<f\d+[rv]\d?\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[1]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t).replace("{", "").replace("}", "").replace(",", ".")
        ws = [w for w in t.split(".") if w]
        if c["filter_first"]:
            ws = [w for w in ws if re.fullmatch("[a-z]+", w)]
        if ws:
            yield ws


def run(**change):
    c = {**BASE, **change}
    split = (lambda w: tuple(TOK.findall(w))) if c["glyphs"] else tuple
    ok = re.compile("[a-z]+").fullmatch
    mid, fin = Counter(), []
    for ws in lines(c):
        inner = ws[:-1] if c["first_is_mid"] else ws[1:-1]
        mid.update(split(w) for w in inner if ok(w))
        if ok(ws[-1]):
            fin.append(split(ws[-1]))
    byp = {}
    for w, n in mid.items():
        for k in range(1, len(w)):
            e = "".join(w[k:])
            byp.setdefault(w[:k], Counter())[e, len(w) - k, len(e)] += n

    def tally(stems, top, chars=False):
        out = Counter()
        for s, n in Counter(stems).items():
            for (e, glyphs, length), v in byp.get(s, {}).items():
                if (length if chars else glyphs) <= top:
                    out[e] += n * v
        return out

    ms = [w[:-1] for w in fin if len(w) >= 2 and w[-1] == "m"]
    others = [w[:-1] for w in fin if len(w) >= 2 and w[-1] != "m"]
    a, b = tally(ms, 4), tally(others, 4)
    na, nb = sum(a.values()), sum(b.values())
    top = [e for e, _ in a.most_common(8)]
    t186 = {e: (a[e] / na, b[e] / nb, a[e] / na - b[e] / nb) for e in top}
    groups, wa, wb, tot = {}, 0.0, 0.0, 0
    for g, n in Counter(s[-1] for s in ms).most_common():
        x = tally([s for s in ms if s[-1] == g], c["t193_max"], c["t193_chars"])
        y = tally([s for s in others if s[-1] == g], c["t193_max"], c["t193_chars"])
        nx, ny = sum(x.values()), sum(y.values())
        if nx < c["min_n"] or ny < c["min_n"]:
            continue
        p, q = x["iin"] / nx, y["iin"] / ny
        groups[g] = (n, p, q, p - q)
        wa, wb, tot = wa + n * p, wb + n * q, tot + n
    return {"m_words": len(ms), "top": top, "t186": t186, "groups": groups,
            "weighted": (wa - wb) / tot}


T186 = dict(iin=("25.7", "7.0", "+18.7"), r=("16.6", "5.7", "+10.9"), l=("13.8", "5.4", "+8.4"),
            **{"in": ("11.0", "4.8", "+6.2")}, ir=("3.4", "0.9", "+2.4"), m=("1.2", "0.4", "+0.8"),
            iiin=("1.2", "0.3", "+0.9"), n=("1.2", "8.0", "-6.9"))
T193 = {"a": (496, "33.6", "36.1", "-2.4"), "o": (92, "0.6", "0.6", "+0.1"),
        "i": (29, "2.5", "0.6", "+1.9"), "d": (2, "0.0", "0.0", "+0.0"),
        "y": (2, "0.0", "0.0", "+0.0"), "l": (2, "0.0", "0.0", "+0.0"),
        "e": (1, "0.0", "0.0", "+0.0")}


def fmt(v, signed=False):
    return f"{100 * v:+.1f}" if signed else f"{100 * v:.1f}"


def checks(r):
    rows = [("-m words", 625, r["m_words"])]
    rows.append(("T186 rows in order", " ".join(T186), " ".join(r["top"])))
    for e, t in T186.items():
        got = r["t186"].get(e)
        for i, col in enumerate(("m share", "baseline", "difference")):
            rows.append((f"T186 -{e} {col}", t[i], fmt(got[i], i == 2) if got else "missing"))
    rows.append(("T193 groups in order", " ".join(T193), " ".join(r["groups"])))
    for g, t in T193.items():
        got = r["groups"].get(g)
        for i, col in enumerate(("n", "m share", "other share", "difference")):
            v = "missing" if not got else got[0] if i == 0 else fmt(got[i], i == 3)
            rows.append((f"T193 {g} {col}", t[i], v))
    rows.append(("T193 weighted difference", "-1.8", fmt(r["weighted"], True)))
    iin = r["t186"]["iin"][2]
    rows.append(("T186 call: top ending iin and difference >= 15", "True",
                 str(r["top"][0] == "iin" and iin >= .15)))
    rows.append(("T193 call: weighted difference under 15", "True", str(r["weighted"] < .15)))
    return [(n, str(t), str(v), "exact", "yes", "yes" if str(t) == str(v) else "no")
            for n, t, v in rows]


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    r = run()
    base = checks(r)
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("name", "reviewed", "recount", "tolerance", "deciding", "pass"))
        w.writerows(base)
    with open(out / "unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("step", "reviewed_convention", "alternative", "failing_rows_with_alternative",
                    "m_words", "iin_difference", "weighted_difference", "calls_hold"))
        for key, (text, value, alt) in BACK.items():
            v = run(**{key: value})
            c = checks(v)
            w.writerow((key, text, alt, sum(x[5] == "no" for x in c), v["m_words"],
                        fmt(v["t186"]["iin"][2], True), fmt(v["weighted"], True),
                        all(x[5] == "yes" for x in c[-2:])))
    (out / "recount.json").write_text(json.dumps(r, indent=1) + "\n")
    fails = [x for x in base if x[5] == "no"]
    print(f"{len(base)} checks, {len(fails)} failing")
    for x in fails:
        print(*x[:3], sep=" | ")


if __name__ == "__main__":
    main(sys.argv[1])
