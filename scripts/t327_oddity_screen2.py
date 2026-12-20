"""T327: T325's oddity screen with nulls inside the line (word pairs) and inside the paragraph (line pairs). A and B.
Usage: t327_oddity_screen2.py REPO BIBLES WORK DL TEXT [TEXT...]   writes JSON lines (TEXT: voynich planted neg1 neg2 neg3 linestyle latin)
       t327_oddity_screen2.py REPO BIBLES WORK DL --report FILE...  writes the markdown"""
import collections, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t325_oddity_screen as T  # noqa: E402

LAYOUT = {("line start -> next line start", "nw", "nw")}


def pairings(paras):
    W = []; NW = []; out = collections.defaultdict(list)
    for pi, p in enumerate(paras):
        L = p["lines"]; nl = len(L); ids = []
        for li, l in enumerate(L):
            row = []
            for w in l: row.append(len(W)); W.append(w); NW.append(min(len(l), 14))
            ids.append(row); n = len(row)
            for d in (1, 2, 3):
                for k in range(n - d): out[f"word i -> word i+{d}"].append((row[k], row[k + d], (pi, li, T.posclass(k + d, n))))
        for li in range(nl - 1):
            a, b = ids[li], ids[li + 1]; s = (pi, li + 1 == nl - 1)
            out["line start -> next line start"].append((a[0], b[0], s))
            out["line end -> next line end"].append((a[-1], b[-1], s))
            out["line end -> next line start"].append((a[-1], b[0], s))
            for k in range(1, min(len(a), len(b))): out["word above -> word below (same rank)"].append((a[k], b[k], s + (min(k, 5), k == len(b) - 1)))
            if li + 2 < nl: out["line start -> start two lines down"].append((a[0], ids[li + 2][0], (pi, li + 2 == nl - 1)))
    feats = {"F": [w[0] for w in W], "L": [w[-1] for w in W], "len": [min(len(w), 7) for w in W], "word": W, "nw": NW}
    return feats, out


T.pairings = pairings


def report(files):
    R = collections.defaultdict(dict)
    for f in files:
        for line in Path(f).read_text().splitlines():
            d = json.loads(line); R[(d["text"], d["lang"])][(d["pairing"], d["fx"], d["fy"])] = d
    odd = lambda t, l, keep=lambda k: True: sum(len(d["cells"]) for k, d in R[(t, l)].items() if k not in LAYOUT and keep(k))
    horiz = lambda k: k[0].startswith("word i")
    print("## T327: oddity screen with nulls inside the line and inside the paragraph\n")
    print(f"As T325 (pairings, features, cell rule: expected >= {T.EMIN:.0f}, |z| >= {T.ZCUT:.0f}, outside all {T.NPERM} null values), but word pairs are permuted only "
          f"within the same line and place class (first, second, middle, last) and line pairs only within the same paragraph and last-line flag "
          f"(same-rank words also by rank and last-in-line). Words per line is reported but not counted: the negatives keep line lengths by construction.\n")
    print("### Controls\n\n| Text | Lang | Odd cells counted | Rhyme (word i -> i+1, L L) same-glyph z | Right margin (line ends, L L) same-glyph z |\n|---|---|---:|---:|---:|")
    for t in ("planted", "neg1", "neg2", "neg3", "linestyle"):
        for l in "AB":
            a = R[(t, l)][("word i -> word i+1", "L", "L")]["same_z"]; b = R[(t, l)][("line end -> next line end", "L", "L")]["same_z"]
            n = odd(t, l, horiz) if t == "linestyle" else odd(t, l)
            print(f"| {t}{' (word pairs only)' if t == 'linestyle' else ''} | {l} | {n} | {a:.1f} | {b:.1f} |")
    pos = all(R[("planted", l)][("word i -> word i+1", "L", "L")]["same_z"] >= T.ZCUT and R[("planted", l)][("line end -> next line end", "L", "L")]["same_z"] <= -T.ZCUT for l in "AB")
    nfa = sum(odd(t, l) for t in ("neg1", "neg2", "neg3") for l in "AB") + sum(odd("linestyle", l, horiz) for l in "AB"); ok = pos and nfa <= 3
    print(f"\n- Planted rhyme and right-margin avoidance found in A and B: {pos}. Odd cells in the 8 negatives: {nfa} (allowed 3) -> {'pass' if ok else 'FAIL'}\n")
    print("### Every relation\n\n| Pairing | Features | Voynich A MI z | A same O/E (z) | Voynich B MI z | B same O/E (z) | Latin A MI z | Latin A same O/E (z) | Latin B MI z | Latin B same O/E (z) |\n|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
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
                pr = "same word" if x == "=" else f"{x} -> {y}"
                print(f"| {k[0]} | {k[1]} -> {k[2]} | {l} | {pr} | {o} | {e:.1f} | {o / e:.2f} | {z:.1f} |")
    print(f"\n- Controls {'pass' if ok else 'FAIL'}. Voynich odd cells: A {odd('voynich', 'A')}, B {odd('voynich', 'B')}. Latin: A {odd('latin', 'A')}, B {odd('latin', 'B')}.")


if __name__ == "__main__":
    if sys.argv[5] == "--report": report(sys.argv[6:]); sys.exit()
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); rows = T.zl_lines(repo); hdr = T.headers(repo)
    P = {l: T.build(rows, l, hdr) for l in "AB"}
    for t in sys.argv[5:]:
        for l in "AB":
            s = 7 if l == "A" else 1007
            text = (P[l] if t == "voynich" else T.planted(P[l], s) if t == "planted" else T.negative(P[l], s + int(t[3:])) if t.startswith("neg")
                    else T.linestyle(P[l], s) if t == "linestyle" else T.latin(P[l], T.pliny(Path(sys.argv[4]), range(20, 28)), 0 if l == "A" else 60000))
            for d in T.screen(text, s + 13): print(json.dumps(dict(d, text=t, lang=l)), flush=True)
