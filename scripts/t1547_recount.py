"""T1547: independent recount of T103 stream rho (re-cut Latin, syllables, blocks) and Voynich A/B.
Usage: t1547_recount.py DL OUT   (standard library only)"""
import sys, re, random, json, math
from collections import Counter
from pathlib import Path

DL = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
UNITS6 = ("cth", "ckh", "cph", "cfh", "ch", "sh")
VOWELS = set("aeiouy")
STOPS = set("pbtdcg"); LIQ = set("lr")
NDRAW = 40


def spearman(xs, ys):
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    a, b = rk(xs), rk(ys); n = len(a); ma = sum(a) / n; mb = sum(b) / n
    sab = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    saa = sum((p - ma) ** 2 for p in a); sbb = sum((q - mb) ** 2 for q in b)
    return sab / math.sqrt(saa * sbb)


def stream_rho(lines):
    """lines: list of lists of units; a unit is a tuple of glyphs. Returns (rho, cells)."""
    across = Counter(); within = Counter()
    for ln in lines:
        for a, b in zip(ln, ln[1:]): across[(a[-1], b[0])] += 1
        for u in ln:
            for x, y in zip(u, u[1:]): within[(x, y)] += 1
    na = sum(across.values()); nw = sum(within.values())
    ax = Counter(); ay = Counter(); wx = Counter(); wy = Counter()
    for (x, y), c in across.items(): ax[x] += c; ay[y] += c
    for (x, y), c in within.items(): wx[x] += c; wy[y] += c
    xs, ys = [], []
    for (x, y) in sorted(across):
        e = ax[x] * ay[y] / na
        if e < 20 or wx[x] == 0 or wy[y] == 0: continue
        xs.append(across[(x, y)] / e); ys.append(within[(x, y)] / (wx[x] * wy[y] / nw))
    return spearman(xs, ys), len(xs)


def cut8(units):
    return [units[i:i + 8] for i in range(0, len(units), 8)]


def glyphs_latin(s): return tuple(s)


def latin_words():
    t = (DL / "bible" / "Latin.xml").read_text(encoding="utf-8")
    segs = re.findall(r"<seg id='[^']*' type='verse'>(.*?)</seg>", t, re.S)
    out = []
    for seg in segs:
        for tok in seg.split():
            w = "".join(ch for ch in tok.lower() if "a" <= ch <= "z")
            if w: out.append(w)
    return out


def syllabify(w, mode):
    nuc = [(m.start(), m.end()) for m in re.finditer("[aeiouy]+", w)]
    if len(nuc) <= 1: return [w]
    cuts = []
    for (s1, e1), (s2, e2) in zip(nuc, nuc[1:]):
        gap = w[e1:s2]; n = len(gap); k = 1  # k consonants go right
        if mode == "S2": k = 1
        else:
            def valid(c):
                if len(c) == 1: return True
                if len(c) == 2 and c[0] in STOPS and c[1] in LIQ: return True
                if mode == "S1" and len(c) == 2 and c[0] == "s" and c[1] in STOPS: return True
                if len(c) == 3 and c[0] == "s" and c[1] in STOPS and c[2] in LIQ and mode == "S1": return True
                return False
            k = max(j for j in range(1, n + 1) if valid(gap[n - j:]))
        cuts.append(e1 + n - k)
    parts = []; prev = 0
    for c in cuts: parts.append(w[prev:c]); prev = c
    parts.append(w[prev:])
    return parts


def syllables(words, mode):
    out = []
    for w in words: out.extend(syllabify(w, mode))
    return out


def blocks(letters, n=4):
    return [letters[i:i + n] for i in range(0, len(letters) - n + 1, n)]


def recut_perm(words, rng):
    letters = "".join(words); lens = [len(w) for w in words]; rng.shuffle(lens)
    out = []; p = 0
    for L in lens: out.append(letters[p:p + L]); p += L
    return out


def recut_bern(words, rng):
    letters = "".join(words); p = len(words) / len(letters); out = []; cur = []
    for ch in letters:
        cur.append(ch)
        if rng.random() < p: out.append("".join(cur)); cur = []
    if cur: out.append("".join(cur))
    return out


def rho_of(units):
    return stream_rho(cut8([tuple(u) for u in units]))


# ---- Voynich ----
def tok_glyphs(w):
    out = []; i = 0
    while i < len(w):
        for u in UNITS6:
            if w.startswith(u, i): out.append(u); i += len(u); break
        else: out.append(w[i]); i += 1
    return tuple(out)


def zl_lines(braces="delete", labels=True, comma="break"):
    pages = {"A": [], "B": []}; lang = None
    for raw in (DL / "ivtff" / "ZL3b-n.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        if raw.startswith("#") or not raw.strip(): continue
        m = re.match(r"<(f\d+[rv]\d*)>\s+<!(.*)>", raw)
        if m:
            mm = re.search(r"\$L=(.)", m.group(2)); lang = mm.group(1) if mm else None; continue
        m = re.match(r"<(f\d+[rv]\d*)\.(\d+)[^,>]*,([^>]*)>\s+(.*)", raw)
        if not m or lang not in ("A", "B"): continue
        ltype = m.group(3); txt = m.group(4)
        if not labels and ltype[1:2] == "L": continue
        txt = re.sub(r"<[-~]>", ".", txt)
        txt = re.sub(r"<[^>]*>", "", txt)
        for _ in range(3):
            txt = re.sub(r"\[([^\[\]:]*):[^\[\]]*\]", r"\1", txt)
        if braces == "delete": txt = re.sub(r"\{[^}]*\}", "", txt)
        else: txt = re.sub(r"[{}]", "", txt)
        txt = re.sub(r"@\d+;", "", txt)
        if comma == "break": txt = txt.replace(",", ".")
        else: txt = txt.replace(",", "")
        words = [w for w in txt.split(".") if w]
        if words: pages[lang].append([tok_glyphs(w) for w in words])
    return pages


def fmt(r): return f"{r:+.2f}"


def main():
    L = []; P = L.append; res = {}
    words = latin_words(); P(f"Latin words in file: {len(words)}")
    w30 = words[:30000]; letters30 = sum(len(w) for w in w30)
    P(f"first 30000 words: {len(w30)} words, {letters30} letters")
    r, k = rho_of(w30); res["words"] = (r, k); P(f"words: rho {fmt(r)} cells {k} lines {len(cut8(w30))}")
    P("\n## syllabifier checks (T042 row example)")
    for mode in ("S1", "S2", "S3"):
        P(f"{mode}: " + " ".join("-".join(syllabify(w, mode)) for w in ["principio", "creavit", "terram", "spiritus"]))
    for mode in ("S1", "S2", "S3"):
        sy = syllables(w30, mode); r, k = rho_of(sy); res["syl_" + mode] = (r, k)
        P(f"syllables {mode} (syllables of first 30000 words): {len(sy)} units, rho {fmt(r)} cells {k}")
        sy2 = syllables(words, mode)[:30000]; r2, k2 = rho_of(sy2); res["syl30k_" + mode] = (r2, k2)
        P(f"syllables {mode} (first 30000 syllables): rho {fmt(r2)} cells {k2}")
    bl = blocks("".join(w30)); r, k = rho_of(bl); res["blocks"] = (r, k)
    P(f"\n4-letter blocks of the 30000-word stream: {len(bl)} blocks, rho {fmt(r)} cells {k}")
    bl2 = blocks("".join(words))[:30000]; r, k = rho_of(bl2); res["blocks30k"] = (r, k)
    P(f"4-letter blocks, first 30000 blocks: rho {fmt(r)} cells {k}")
    P(f"\n## random re-cut, {NDRAW} draws (seeds 0..{NDRAW - 1})")
    for name, fn in (("perm", recut_perm), ("bern", recut_bern)):
        rs = []; ks = []
        for s in range(NDRAW):
            u = fn(w30, random.Random(s)); r, k = rho_of(u); rs.append(r); ks.append(k)
            P(f"{name} seed {s}: units {len(u)} rho {r:.4f} cells {k}")
        m = sum(rs) / NDRAW; sd = math.sqrt(sum((x - m) ** 2 for x in rs) / (NDRAW - 1))
        mk = sum(ks) / NDRAW; sk = math.sqrt(sum((x - mk) ** 2 for x in ks) / (NDRAW - 1))
        P(f"{name}: rho mean {m:.4f} sd {sd:.4f} min {min(rs):.4f} max {max(rs):.4f}; cells mean {mk:.2f} sd {sk:.2f} min {min(ks)} max {max(ks)}")
        res["recut_" + name] = dict(rho_mean=m, rho_sd=sd, rho_min=min(rs), cells_mean=mk, cells_sd=sk, cells_min=min(ks), cells_max=max(ks))
    P("\n## Voynich token calibration (T097: A 11,232 words, B 23,039; T104 lines A 1,514, B 2,439)")
    cal = {}
    for braces in ("delete", "keep"):
        for labels in (True, False):
            for comma in ("break", "join"):
                pg = zl_lines(braces, labels, comma)
                key = f"braces={braces} labels={labels} comma={comma}"
                cal[key] = {LG: (sum(len(l) for l in pg[LG]), len(pg[LG])) for LG in "AB"}
                P(f"{key}: A words {cal[key]['A'][0]} lines {cal[key]['A'][1]}; B words {cal[key]['B'][0]} lines {cal[key]['B'][1]}")
    P("\n## Voynich rho (all loader variants, shown; the calibrated one is named in README)")
    for key in cal:
        b, lb, cm = [x.split("=")[1] for x in key.split()]
        pg = zl_lines(b, lb == "True", cm)
        for LG in "AB":
            r, k = stream_rho(pg[LG]); res[f"voy{LG} {key}"] = (r, k)
            P(f"Voynich {LG} {key}: rho {fmt(r)} cells {k}")
    (OUT / "counts.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (OUT / "counts.json").write_text(json.dumps(res, sort_keys=True, indent=1), encoding="utf-8")
    print("\n".join(L))


main()
