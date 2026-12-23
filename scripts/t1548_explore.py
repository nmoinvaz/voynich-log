"""T1548 exploratory: which Voynich loader cell reproduces T056's four pair counts. Usage: t1548_explore.py DL"""
import itertools, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
sys.argv = [sys.argv[0], sys.argv[1], "/dev/null"]
import t1548_recount as T

pages, rows = T.zl(T.DL / "ivtff" / "ZL3b-n.txt")
TARGET = (9675, 1443, 20572, 2385)

def clean2(text, comma, brk, qm):
    t = text.replace("<->", ".").replace("<~>", ".")
    t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"@\d+;", "", t)
    if brk == "first": t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    elif brk == "second": t = re.sub(r"\[[^:\]]*:([^\]]*)\]", r"\1", t)
    t = re.sub(r"\{[^}]*\}", "", t).replace("'", "").replace(",", "." if comma == "break" else "")
    out = []
    for w in t.split("."):
        if not w: continue
        if brk == "drop" and "[" in w: continue
        if "?" in w:
            if qm == "drop": continue
            w = w.replace("?", "")
        w = "".join(c for c in w if "a" <= c <= "z")
        if w: out.append(w)
    return out

def counts(sel, comma, brk, qm, split_par):
    out = {"A": [], "B": []}; last = {"A": None, "B": None}
    for pg, code, text in rows:
        L = pages.get(pg)
        if L not in out or not sel(code): continue
        ws = clean2(text, comma, brk, qm)
        if not ws: continue
        new = pg != last[L] or (split_par and rows_is_start[(pg, id(text))])
        if pg != last[L]: out[L].append([]); last[L] = pg
        out[L][-1].append(ws)
    r = []
    for L in "AB":
        wi = sum(len(ln) - 1 for p in out[L] for ln in p); ac = sum(len(p) - 1 for p in out[L])
        r += [wi, ac]
    return tuple(r)

sels = {"P*": lambda c: c[0] == "P", "P0": lambda c: c == "P0", "P0P1": lambda c: c in ("P0", "P1"), "P*-bcr": lambda c: c[0] == "P" and c[1] in "01t",
        "P*L*": lambda c: c[0] in "PL", "not-L": lambda c: c[0] != "L", "not-LC": lambda c: c[0] not in "LC", "P0Pt": lambda c: c in ("P0", "Pt")}
best = []
for (sn, sel), comma, brk, qm in itertools.product(sels.items(), ("break", "delete"), ("first", "second", "drop"), ("delete", "drop")):
    c = counts(sel, comma, brk, qm, False)
    best.append((sum(abs(a - b) for a, b in zip(c, TARGET)), sn, comma, brk, qm, c))
best.sort()
for b in best[:12]: print(b)
