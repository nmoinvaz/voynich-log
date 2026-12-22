"""T947: independent recount of T940's slot-class null. Written from results/t940/{plan,README}.md only."""
import csv
import math
import random
import re
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("results/t947")
DL = Path(sys.argv[2]) if len(sys.argv) > 2 else Path.home() / "w550/dl/ivtff"
OUT.mkdir(parents=True, exist_ok=True)

TARGET = {  # (words, types, R, null_mean, D, p_low)
    "IT2a-A": (11081, 2926, .444, .448, -.004, .316),
    "IT2a-B": (22797, 4470, .392, .444, -.052, .001),
    "ZL3b-A": (11194, 2887, .437, .441, -.004, .248),
    "ZL3b-B": (23002, 4402, .397, .451, -.054, .001),
}
FILES = {"IT2a": "IT2a-n.txt", "ZL3b": "ZL3b-n.txt"}

UNITS = ("cth", "ckh", "cph", "cfh", "ch", "sh")
EXT = re.compile(r"@\d+;")
GLYPH_RE_CHSH = re.compile(r"ch|sh|[a-z]")
GLYPH_RE = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")


def glyphs(word):
    return GLYPH_RE.findall(word)


def glyphs_chsh(word):
    g = GLYPH_RE_CHSH.findall(word)
    return g if "".join(g) == word else list(word)


def glyphs_plain(word):
    return list(word)


def line_words(text, comma="space", gap="space", alt="first", q="keep", apos="drop", brace="keep", filt="none"):
    out = []
    text = re.sub(r"<[-~]>", "." if gap == "space" else "", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = text.replace(",", "." if comma == "space" else "")
    text = text.replace("'", "" if apos == "drop" else "'")
    pick = 0 if alt == "first" else 1
    text = re.sub(r"\[([^:\]]*):([^\]]*)\]", lambda mm: mm.group(1 + pick), text)
    text = re.sub(r"\{([^}]*)\}", (lambda mm: mm.group(1)) if brace == "keep" else "", text)
    for w in text.split("."):
        w = w.strip()
        if not w:
            continue
        if "?" in w and q == "drop":
            continue
        if filt == "az" and not re.fullmatch(r"[a-z]+", w):
            continue
        out.append(w)
    return out


def parse(fname, comma="space", gap="space", alt="first", q="keep", apos="drop", brace="keep",
          loci="P", filt="none", pages="all"):
    """Return {A: [words], B: [words]} for one IVTFF file."""
    cells = {"A": [], "B": []}
    lang = None
    for line in open(fname, encoding="latin-1"):
        line = line.rstrip("\n")
        if line.startswith("#") or not line.strip():
            continue
        m = re.match(r"<(f\w+)>\s", line)
        if m and "." not in m.group(1):
            lm = re.search(r"\$L=(\S+?)[ >]", line)
            lang = lm.group(1) if lm else None
            if pages == "num" and not re.fullmatch(r"f\d+[rv]\d?", m.group(1)):
                lang = None
            continue
        m = re.match(r"<(f\w+)\.(\d+)[a-z]?,([^>]*)>\s*(.*)$", line)
        if not m:
            continue
        loc, text = m.group(3), m.group(4)
        ltype = loc[1:] if loc[0] in "@+*=-&~" else loc
        if loci == "P" and not ltype.startswith("P"):
            continue
        if loci == "PC" and not (ltype.startswith("P") or ltype.startswith("C") or ltype.startswith("R")):
            continue
        if lang not in ("A", "B"):
            continue
        cells[lang].extend(line_words(text, comma, gap, alt, q, apos, brace, filt))
    return cells


def slot_classes(types_g, cut="mid", ncls=5):
    """types_g: list of glyph lists (sorted-type order). Return dict glyph->class, per-glyph table."""
    pos_sum, cnt, first = {}, {}, {}
    for ti, t in enumerate(types_g):
        L = len(t)
        for i, g in enumerate(t):
            pos_sum[g] = pos_sum.get(g, 0.0) + (i + .5) / L
            cnt[g] = cnt.get(g, 0) + 1
            first.setdefault(g, (ti, i))
    order = sorted(cnt, key=lambda g: (pos_sum[g] / cnt[g], first[g]))
    N = sum(cnt.values())
    cls, cum, table = {}, 0, []
    for g in order:
        n = cnt[g]
        if cut == "mid":
            c = int(ncls * (cum + n / 2) // N)
        elif cut == "before":
            c = int(ncls * cum // N)
        else:  # after
            c = min(ncls - 1, int(math.ceil(ncls * (cum + n) / N)) - 1)
        c = min(c, ncls - 1)
        cls[g] = c
        table.append((g, n, pos_sum[g] / n, c))
        cum += n
    return cls, table


def build(words, cut="mid", gl=glyphs):
    types = sorted(set(words))
    tg = [gl(t) for t in types]
    tg = [(t, g) for t, g in zip(types, tg) if len(g) >= 4]
    types = [t for t, _ in tg]
    tg = [g for _, g in tg]
    cls, table = slot_classes(tg, cut)
    vocab = {g: i for i, g in enumerate(sorted({g for t in tg for g in t}))}
    Lmax = max(len(t) for t in tg)
    M = -np.ones((len(tg), Lmax), dtype=np.int32)
    C = -np.ones((len(tg), Lmax), dtype=np.int8)
    for i, t in enumerate(tg):
        for j, g in enumerate(t):
            M[i, j] = vocab[g]
            C[i, j] = cls[g]
    return types, M, C, table


def R_of(M):
    rep = np.zeros(M.shape[0], dtype=bool)
    for d in range(2, M.shape[1]):
        rep |= ((M[:, :-d] == M[:, d:]) & (M[:, d:] >= 0)).any(axis=1)
    return rep.mean()


def class_index(C, ncls=5):
    valid = C >= 0
    return [np.nonzero((C == k) & valid) for k in range(ncls)]


def shuffled_R(M, idx, rng, n):
    out = np.empty(n)
    for s in range(n):
        S = M.copy()
        for ii in idx:
            vals = M[ii]
            S[ii] = vals[rng.permutation(len(vals))]
        out[s] = R_of(S)
    return out


def score(words, label, cut="mid", nshuf=4000, gl=glyphs):
    types, M, C, table = build(words, cut, gl)
    R = R_of(M)
    idx = class_index(C)
    rng = np.random.default_rng(int.from_bytes(f"947:{label}".encode(), "little") % (2 ** 32))
    Rs = shuffled_R(M, idx, rng, nshuf)
    nm = Rs.mean()
    D = R - nm
    p_low = (1 + np.sum(Rs[:1000] - nm <= D)) / 1001
    p_high = (1 + np.sum(Rs[:1000] - nm >= D)) / 1001
    return dict(words=len(words), types=len(types), R=R, null_mean=nm, null20=Rs[:20].mean(),
                D=D, D20=R - Rs[:20].mean(), sd=Rs.std(), p_low=p_low, p_high=p_high,
                classes=[int((C == k).sum()) for k in range(5)]), table, types, M, C


def controls():
    rows = []
    # hand check
    toy = ["abca", "abcd", "aabc"]
    r, table, *_ = score(toy, "toy", nshuf=200, gl=glyphs_plain)
    ok = abs(r["R"] - 1 / 3) < 1e-9 and abs(r["D"]) < 1e-9 and [t[3] for t in table] == [1, 2, 3, 4]
    rows.append(("hand_toy", "R=1/3, D=0, classes a1 b2 c3 d4 (hand)", f"R={r['R']:.4f} D={r['D']:.4f} cls={[t[3] for t in table]}", "pass" if ok else "FAIL"))
    # iid plant
    rng = random.Random(947)
    alpha = [chr(97 + i) for i in range(20)]
    wts = [1 / (i + 1) for i in range(20)]
    Ds = []
    for c in range(20):
        ws = ["".join(rng.choices(alpha, wts, k=rng.randint(4, 9))) for _ in range(4400)]
        r, *_ = score(ws, f"iid{c}", nshuf=100, gl=glyphs_plain)
        Ds.append(r["D"])
    m = sum(Ds) / len(Ds)
    rows.append(("plant_iid", "mean D of 20 copies within .003 of 0", f"mean D={m:+.4f} min={min(Ds):+.4f} max={max(Ds):+.4f}", "pass" if abs(m) < .003 else "FAIL"))
    # forced-repeat plant
    ws = []
    for _ in range(3000):
        L = rng.randint(4, 9)
        w = rng.choices(alpha, wts, k=L)
        j = rng.randint(2, L - 1)
        w[j] = w[0]
        ws.append("".join(w))
    r, *_ = score(ws, "forced", nshuf=100, gl=glyphs_plain)
    rows.append(("plant_forced_repeat", "R=1.0 and D>0.05", f"R={r['R']:.4f} D={r['D']:+.4f}", "pass" if r["R"] == 1.0 and r["D"] > .05 else "FAIL"))
    # deficit plant: iid Zipf lexicon, then remove repeats in 35% of types
    ws = ["".join(rng.choices(alpha, wts, k=rng.randint(4, 9))) for _ in range(4400)]
    r0, *_ = score(ws, "pre", nshuf=100, gl=glyphs_plain)
    ws2 = []
    for w in ws:
        w = list(w)
        if rng.random() < .35:
            for j in range(2, len(w)):
                if w[j] in w[:j - 1]:
                    pool = [c for c in "abcdefghijklmnopqrst" if c not in w]
                    w[j] = rng.choice(pool)
        ws2.append("".join(w))
    r1, *_ = score(ws2, "post", nshuf=100, gl=glyphs_plain)
    rows.append(("plant_deficit", "deficit plant: D drops by more than .04 vs untouched", f"D untouched={r0['D']:+.4f}, planted={r1['D']:+.4f}", "pass" if r1["D"] < r0["D"] - .04 else "FAIL"))
    with open(OUT / "controls.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["control", "bar", "result", "status"])
        w.writerows(rows)
    for r in rows:
        print(*r, sep=" | ")
    return all(r[3] == "pass" for r in rows)


PRIMARY = dict()  # plain reading


def cells_for(cfg):
    out = {}
    for ed, fn in FILES.items():
        c = parse(DL / fn, **cfg)
        for lg in "AB":
            out[f"{ed}-{lg}"] = c[lg]
    return out


if __name__ == "__main__":
    mode = sys.argv[3] if len(sys.argv) > 3 else "all"
    if mode in ("all", "controls"):
        ok = controls()
        print("controls ok:", ok)
        if not ok or mode == "controls":
            sys.exit(0 if ok else 1)
    import json
    cfgs = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {"primary": {}}
    cut_default = sys.argv[5] if len(sys.argv) > 5 else "mid"
    nshuf = int(sys.argv[6]) if len(sys.argv) > 6 else 4000
    cellsel = sys.argv[7].split(",") if len(sys.argv) > 7 else list(TARGET)
    fn = OUT / f"counts_{mode}.csv"
    with open(fn, "a", newline="") as f:
        w = csv.writer(f)
        for name, cfg in cfgs.items():
            cfg = dict(cfg)
            cut = cfg.pop("cut", cut_default)
            gl = glyphs_chsh if cfg.pop("units", "full") == "chsh" else glyphs
            cells = cells_for(cfg)
            for lab in cellsel:
                r, table, *_ = score(cells[lab], lab, cut, nshuf, gl)
                row = [name, cut, lab, r["words"], r["types"], f"{r['R']:.4f}", f"{r['null_mean']:.4f}",
                       f"{r['null20']:.4f}", f"{r['D']:+.4f}", f"{r['D20']:+.4f}", f"{r['sd']:.4f}",
                       f"{r['p_low']:.3f}", " ".join(map(str, r["classes"]))]
                w.writerow(row)
                f.flush()
                print(*row, sep=",")
