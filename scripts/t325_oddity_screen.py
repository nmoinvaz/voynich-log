"""T325: screen two-slot relations between nearby words and lines for odd pairs (excess or deficit). A and B.
Usage: t325_oddity_screen.py REPO BIBLES WORK DL TEXT [TEXT...]   writes JSON lines (TEXT: voynich planted neg1 neg2 neg3 linestyle latin)
       t325_oddity_screen.py REPO BIBLES WORK DL --report FILE...  writes the markdown"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

NPERM, ZCUT, EMIN = 200, 4.0, 5.0
RHYME, AVOID = 0.25, 0.6
GLYPH = {"F", "L"}
H_FEATS = [("L", "F"), ("F", "F"), ("L", "L"), ("F", "L"), ("len", "len"), ("word", "word")]
PAIRINGS = {
    "word i -> word i+1": H_FEATS, "word i -> word i+2": H_FEATS, "word i -> word i+3": H_FEATS,
    "line start -> next line start": [("F", "F"), ("L", "L"), ("F", "L"), ("L", "F"), ("len", "len"), ("word", "word"), ("nw", "nw")],
    "line start -> start two lines down": [("F", "F"), ("word", "word")],
    "line end -> next line end": [("F", "F"), ("L", "L"), ("F", "L"), ("L", "F"), ("len", "len"), ("word", "word")],
    "line end -> next line start": [("L", "F"), ("F", "F"), ("L", "L"), ("word", "word")],
    "word above -> word below (same rank)": [("F", "F"), ("L", "L"), ("L", "F"), ("word", "word")],
}


def build(rows, lang, hdr):
    paras = []; cur = None
    for lg, page, words, start, _ in rows:
        if lg != lang or not words: continue
        if start or cur is None or cur["page"] != page:
            cur = dict(page=page, sec=hdr.get(page, {}).get("I"), lines=[]); paras.append(cur)
        cur["lines"].append([tuple(w) for w in words])
    return paras


def posclass(k, n): return "first" if k == 0 else "last" if k == n - 1 else "second" if k == 1 else "mid"
def lineclass(li, nl): return "pfirst" if li == 0 else "plast" if li == nl - 1 else "other"


def pairings(paras):
    """Word table plus, per pairing, (first id, second id, stratum of the second)."""
    W = []; NW = []; out = collections.defaultdict(list)
    for pi, p in enumerate(paras):
        L = p["lines"]; nl = len(L); ids = []
        for li, l in enumerate(L):
            row = []
            for w in l: row.append(len(W)); W.append(w); NW.append(min(len(l), 14))
            ids.append(row)
            n = len(row)
            for d in (1, 2, 3):
                for k in range(n - d): out[f"word i -> word i+{d}"].append((row[k], row[k + d], (pi, posclass(k + d, n), lineclass(li, nl))))
        for li in range(nl - 1):
            a, b = ids[li], ids[li + 1]; s = (p["sec"], min(li + 1, 4), li + 1 == nl - 1)
            out["line start -> next line start"].append((a[0], b[0], s))
            out["line end -> next line end"].append((a[-1], b[-1], s))
            out["line end -> next line start"].append((a[-1], b[0], s))
            for k in range(1, min(len(a), len(b))): out["word above -> word below (same rank)"].append((a[k], b[k], s + (min(k, 5), k == len(b) - 1)))
            if li + 2 < nl: out["line start -> start two lines down"].append((a[0], ids[li + 2][0], (p["sec"], min(li + 2, 4), li + 2 == nl - 1)))
    feats = {"F": [w[0] for w in W], "L": [w[-1] for w in W], "len": [min(len(w), 7) for w in W], "word": W, "nw": NW}
    return feats, out


def mi(c):
    n = sum(c.values()); a = collections.Counter(); b = collections.Counter()
    for (x, y), v in c.items(): a[x] += v; b[y] += v
    return sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in c.items()) if n else 0.0


def screen(paras, seed):
    feats, P = pairings(paras); r = random.Random(seed); res = []
    for name, fl in PAIRINGS.items():
        pr = P[name]; A = [a for a, _, _ in pr]; B = [b for _, b, _ in pr]; groups = collections.defaultdict(list)
        for i, (_, _, s) in enumerate(pr): groups[s].append(i)
        groups = [g for g in groups.values() if len(g) > 1]
        X = {fx: [feats[fx][a] for a in A] for fx, _ in fl}

        def count(Bs):
            out = {}
            for fx, fy in fl:
                ys = [feats[fy][b] for b in Bs]
                out[(fx, fy)] = sum(x == y for x, y in zip(X[fx], ys)) if fx == "word" else collections.Counter(zip(X[fx], ys))
            return out
        obs = count(B); nulls = collections.defaultdict(list)
        for _ in range(NPERM):
            nb = B[:]
            for g in groups:
                v = [B[i] for i in g]; r.shuffle(v)
                for i, x in zip(g, v): nb[i] = x
                for i in g:
                    if nb[i] == A[i]:
                        for _ in range(20):
                            j = r.choice(g)
                            if nb[j] != A[i] and nb[i] != A[j]: nb[i], nb[j] = nb[j], nb[i]; break
            for k, v in count(nb).items(): nulls[k].append(v)
        for (fx, fy), o in obs.items():
            ns = nulls[(fx, fy)]; rec = dict(pairing=name, fx=fx, fy=fy, n=len(pr))
            if fx == "word":
                m, sd = statistics.mean(ns), statistics.pstdev(ns) or 1e-9
                rec.update(same_O=o, same_E=m, same_z=(o - m) / sd, cells=[])
                if m >= EMIN and abs(o - m) / sd >= ZCUT and not min(ns) <= o <= max(ns): rec["cells"] = [["=", "=", o, m, (o - m) / sd]]
                res.append(rec); continue
            mo = mi(o); mn = [mi(c) for c in ns]; rec.update(mi=mo, mi_z=(mo - statistics.mean(mn)) / (statistics.pstdev(mn) or 1e-9))
            same = fx in GLYPH and fy in GLYPH or fx == fy
            if same:
                d = [sum(v for (x, y), v in c.items() if x == y) for c in ns]; do = sum(v for (x, y), v in o.items() if x == y)
                rec.update(same_O=do, same_E=statistics.mean(d), same_z=(do - statistics.mean(d)) / (statistics.pstdev(d) or 1e-9))
            keys = set(o) | {k for c in ns for k in c}; cells = []
            for k in keys:
                v = [c.get(k, 0) for c in ns]; m = statistics.mean(v); sd = statistics.pstdev(v) or 1e-9; ov = o.get(k, 0)
                if m >= EMIN: cells.append([k[0], k[1], ov, m, (ov - m) / sd, not min(v) <= ov <= max(v)])
            cells.sort(key=lambda c: -abs(c[4]))
            rec["cells"] = [c[:5] for c in cells if abs(c[4]) >= ZCUT and c[5]]; rec["top"] = [c[:5] for c in cells[:6]]
            res.append(rec)
    return res


def roles(paras):
    for pi, p in enumerate(paras):
        nl = len(p["lines"])
        for li, l in enumerate(p["lines"]):
            for k in range(len(l)): yield pi, li, k, (pi, posclass(k, len(l)), lineclass(li, nl))


def negative(paras, seed):
    """Words permuted among slots of the same paragraph, place in line and line class: no relation survives."""
    r = random.Random(seed); out = [dict(p, lines=[l[:] for l in p["lines"]]) for p in paras]; g = collections.defaultdict(list)
    for pi, li, k, s in roles(paras): g[s].append((pi, li, k))
    for slots in g.values():
        v = [paras[pi]["lines"][li][k] for pi, li, k in slots]; r.shuffle(v)
        for (pi, li, k), w in zip(slots, v): out[pi]["lines"][li][k] = w
    return out


def linestyle(paras, seed):
    """Middle words shuffled inside each line: line vocabulary kept, word order lost."""
    r = random.Random(seed); out = []
    for p in paras:
        q = []
        for l in p["lines"]:
            m = l[1:-1]; r.shuffle(m); q.append(l[:1] + m + l[-1:] if len(l) > 2 else l[:])
        out.append(dict(p, lines=q))
    return out


def planted(paras, seed):
    """Known oddities: adjacent words rhyme 25% of the time; a line's last glyph avoids the line above's 60% of the time."""
    r = random.Random(seed); fin = [g for g, _ in collections.Counter(w[-1] for p in paras for l in p["lines"] for w in l).most_common(6)]; out = []
    for p in paras:
        q = []
        for l in p["lines"]:
            l = l[:]
            for k in range(1, len(l)):
                if len(l[k]) >= 2 and r.random() < RHYME: l[k] = l[k][:-1] + (l[k - 1][-1],)
            q.append(l)
        for i in range(1, len(q)):
            a, b = q[i - 1][-1], q[i][-1]
            if a[-1] == b[-1] and r.random() < AVOID: q[i][-1] = b[:-1] + (r.choice([g for g in fin if g != b[-1]]),)
        out.append(dict(p, lines=q))
    return out


def latin(paras, words, start):
    """Pliny's Latin poured into the same pages, paragraphs and words per line; letters stand for glyphs."""
    i = start; out = []
    for p in paras:
        q = []
        for l in p["lines"]:
            q.append([tuple(words[(i + k) % len(words)]) for k in range(len(l))]); i += len(l)
        out.append(dict(p, lines=q))
    return out


def report(files):
    R = collections.defaultdict(dict)
    for f in files:
        for line in Path(f).read_text().splitlines():
            d = json.loads(line); R[(d["text"], d["lang"])][(d["pairing"], d["fx"], d["fy"])] = d
    fl = lambda t, l: sum(len(d["cells"]) for d in R[(t, l)].values())
    print("## T325: screen of word-to-word and line-to-line relations\n")
    print(f"Pairings inside a line (words 1, 2 and 3 apart) and between consecutive lines of a paragraph (starts, ends, line break, word in the same column). "
          f"Features: first glyph F, last glyph L, length in glyphs, whole word, words per line. Horizontal null: the second word permuted among words of the same paragraph, "
          f"place in line and line class; vertical null: the second line's word permuted among lines of the same section, place in paragraph and last-line flag; "
          f"no self pairs; {NPERM} times. A cell is odd if expected >= {EMIN:.0f}, |z| >= {ZCUT:.0f} and outside every null value.\n")
    print("### Controls\n\n| Text | Lang | Odd cells | Rhyme (word i -> i+1, L L) same-glyph z | Right margin (line ends, L L) same-glyph z |\n|---|---|---:|---:|---:|")
    for t in ("planted", "neg1", "neg2", "neg3", "linestyle"):
        for l in "AB":
            if (t, l) not in R: continue
            a = R[(t, l)][("word i -> word i+1", "L", "L")]["same_z"]; b = R[(t, l)][("line end -> next line end", "L", "L")]["same_z"]
            print(f"| {t} | {l} | {fl(t, l)} | {a:.1f} | {b:.1f} |")
    pos = all(R[("planted", l)][("word i -> word i+1", "L", "L")]["same_z"] >= ZCUT and R[("planted", l)][("line end -> next line end", "L", "L")]["same_z"] <= -ZCUT for l in "AB")
    nfa = sum(fl(t, l) for t in ("neg1", "neg2", "neg3") for l in "AB"); ok = pos and nfa <= 3
    print(f"\n- Planted rhyme and right-margin avoidance found in A and B: {pos}. Odd cells in the 6 shuffled negatives: {nfa} (allowed 3) -> {'pass' if ok else 'FAIL'}\n")
    print("### Every relation: strength and same-glyph rate\n\nMI z: dependence beyond the null. Same O/E: how often the two slots hold the same glyph (or length, or word) against the null.\n")
    print("| Pairing | Features | Voynich A MI z | A same O/E (z) | Voynich B MI z | B same O/E (z) | Latin A MI z | Latin A same O/E (z) | Latin B MI z | Latin B same O/E (z) |\n|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for k in R[("voynich", "A")]:
        row = []
        for t, l in (("voynich", "A"), ("voynich", "B"), ("latin", "A"), ("latin", "B")):
            d = R[(t, l)].get(k, {}); row.append(f"{d['mi_z']:.1f}" if "mi_z" in d else "")
            row.append(f"{d['same_O'] / d['same_E']:.2f} ({d['same_z']:.1f})" if d.get("same_E") else "")
        print(f"| {k[0]} | {k[1]} -> {k[2]} | " + " | ".join(row) + " |")
    print("\n### Odd cells in the Voynich\n\n| Pairing | Features | Lang | Pair | Observed | Expected | O/E | z |\n|---|---|---|---|---:|---:|---:|---:|")
    for l in "AB":
        for k, d in R[("voynich", l)].items():
            for x, y, o, e, z in d["cells"]:
                pr = "same word" if x == "=" else f"{''.join(x) if isinstance(x, list) else x} -> {''.join(y) if isinstance(y, list) else y}"
                print(f"| {k[0]} | {k[1]} -> {k[2]} | {l} | {pr} | {o} | {e:.1f} | {o / e:.2f} | {z:.1f} |")
    print(f"\n- Controls {'pass' if ok else 'FAIL'}. Voynich odd cells: A {fl('voynich', 'A')}, B {fl('voynich', 'B')}. Latin odd cells: A {fl('latin', 'A')}, B {fl('latin', 'B')}.")


if __name__ == "__main__":
    if sys.argv[5] == "--report": report(sys.argv[6:]); sys.exit()
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); rows = zl_lines(repo); hdr = headers(repo)
    P = {l: build(rows, l, hdr) for l in "AB"}
    for t in sys.argv[5:]:
        for l in "AB":
            s = 7 if l == "A" else 1007
            text = (P[l] if t == "voynich" else planted(P[l], s) if t == "planted" else negative(P[l], s + int(t[3:])) if t.startswith("neg")
                    else linestyle(P[l], s) if t == "linestyle" else latin(P[l], pliny(Path(sys.argv[4]), range(20, 28)), 0 if l == "A" else 60000))
            for d in screen(text, s + 13): print(json.dumps(dict(d, text=t, lang=l)), flush=True)
