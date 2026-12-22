"""T946: how far each unstated parse step moves R and D (exact null; no Monte Carlo)."""
import csv, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t946_recount as T  # own recount module (not the reviewed code)

PAGE_OK = T.PAGE_OK


def parse(txt, o):
    t = txt
    t = re.sub(r"<[-~]>", "." if o["gap"] == "space" else "", t)
    if o["brk"] == "first": t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    else: t = re.sub(r"\[([^:\]]*)(?::([^\]]*))?\]", lambda m: m[2] if m[2] is not None else m[1], t)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    t = t.replace(",", "." if o["comma"] == "space" else "")
    ws = [x for x in t.split(".") if x]
    out = []
    for w in ws:
        if o["bad"] == "drop":
            if re.fullmatch(r"[a-z]+", w): out.append(w)
        else:  # strip apostrophes, keep @NNN; as one glyph, drop words with ?
            w = w.replace("'", "")
            if "?" in w or not re.fullmatch(r"(?:@\d+;|[a-z])+", w): continue
            out.append(w)
    return out


def run(dirp, rd, lang, o):
    ws = []
    for no, page, loc, txt, L in T.lines_of(Path(dirp) / f"{rd}-n.txt"):
        if L != lang or not loc.startswith("P"): continue
        if o["fros"] == "no" and not PAGE_OK.fullmatch(page): continue
        ws += parse(txt, o)
    T.GLYPH = re.compile(o["units"] + r"|@\d+;|ch|sh|[a-z]") if o["units"] else re.compile(r"@\d+;|ch|sh|[a-z]")
    byl, nt, rep = T.stat(ws)
    nm = T.null_exact(byl, nt); T.GLYPH = re.compile(r"ch|sh|[a-z]")
    return len(ws), nt, rep, rep / nt, nm, rep / nt - nm


BASE = dict(gap="space", brk="first", comma="space", bad="drop", fros="no", units="")
VARS = [("base (adopted)", {}), ("fRos included", dict(fros="yes")), ("[a:b] second branch", dict(brk="second")),
        ("commas join", dict(comma="join")), ("gap marks join", dict(gap="join")),
        ("apostrophe stripped, @NNN; one glyph", dict(bad="keep")),
        ("cth ckh cph cfh one glyph", dict(units="cth|ckh|cph|cfh"))]
rows = [["variant", "cell", "words", "types4", "repeat_types", "R", "null_exact", "D", "D_vs_base"]]
for name, d in VARS:
    for rd, lang in (("IT2a", "A"), ("IT2a", "B"), ("ZL3b", "A"), ("ZL3b", "B")):
        o = {**BASE, **d}; r = run(sys.argv[1], rd, lang, o); b = run(sys.argv[1], rd, lang, BASE)
        rows.append([name, f"{rd}-{lang}", r[0], r[1], r[2], f"{r[3]:.4f}", f"{r[4]:.4f}", f"{r[5]:.4f}", f"{r[5]-b[5]:+.4f}"])
        print(*rows[-1], flush=True)
csv.writer(open(Path(sys.argv[2]) / "sensitivity.csv", "w", newline="")).writerows(rows)
