"""T149 (exploratory): chants whose domin- words sit at the same word positions as ol in a Voynich paragraph.
Usage: t149_lord_match.py REPO BIBLES WORK DL"""
import bisect, csv, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402

LORD = re.compile(r"^domin(e|us|i|um|o)$")

def chants(dl):
    csv.field_size_limit(10**8); seen, out = set(), []
    for r in csv.DictReader(open(dl / "cantus/csv/chant.csv", encoding="utf-8")):
        w = re.findall(r"[a-z]+", r["full_text"].lower().replace("j", "i").replace("v", "u"))
        if len(w) < 8 or tuple(w) in seen: continue
        seen.add(tuple(w)); T = {i for i, x in enumerate(w) if LORD.match(x)}
        if len(T) >= 2: out.append((len(w), T, w, r["id"], r["genre_id"], r["cantus_id"]))
    out.sort(key=lambda x: x[0])
    return out

def paras(Z, L):
    out, cur, pg0 = [], [], None
    for lg, pg, w, st, en in Z:
        if lg != L: continue
        if st or (cur and pg != pg0): out.append((pg0, cur)); cur = []
        cur += ["".join(x) for x in w]; pg0 = pg
    return [p for p in out + [(pg0, cur)] if p[1]]

def shared(S, T, tol):
    if tol == 0: return len(S & T)
    used, k = set(), 0
    for s in sorted(S):
        for t in (s, s - 1, s + 1):
            if t in T and t not in used: used.add(t); k += 1; break
    return k

def best(n, S, CH, lens, tol):
    lo, hi = bisect.bisect_left(lens, 0.75 * n), bisect.bisect_right(lens, 1.25 * n); top = (0, 0, None)
    for c in CH[lo:hi]:
        k = shared(S, c[1], tol)
        if k >= 2:
            f = 2 * k / (len(S) + len(c[1]))
            if (f, k) > top[:2]: top = (f, k, c)
    return top

def hits(P, word, CH, lens, tol, shuffle=None):
    h, rows = 0, []
    for pg, ws in P:
        S = {i for i, x in enumerate(ws) if x == word}
        if len(S) < 2: continue
        if shuffle: S = set(shuffle.sample(range(len(ws)), len(S)))
        f, k, c = best(len(ws), S, CH, lens, tol)
        if f >= 0.67 and k >= 2: h += 1
        rows.append((f, k, pg, ws, S, c))
    return h, rows

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4])
    CH = chants(dl); lens = [c[0] for c in CH]; Z = zl_lines(Path(sys.argv[1]))
    print(f"{len(CH):,} distinct chant texts with >= 2 domin- words\n")
    keep = {}
    for L in "AB":
        P = paras(Z, L); cnt = Counter(w for _, ws in P for w in ws)
        plac = sorted((w for w in cnt if w != "ol"), key=lambda w: abs(cnt[w] - cnt["ol"]))[:4]
        nP = sum(1 for _, ws in P if sum(x == "ol" for x in ws) >= 2)
        print(f"## Voynich {L}: {len(P)} paragraphs, {nP} with >= 2 ol (ol {cnt['ol']} tokens)\n")
        print("| Positions | Real hits | Shuffled hits (mean, max of 50) | p | Placebo hits |\n|---|---:|---:|---:|---|")
        for tol in (0, 1):
            h, rows = hits(P, "ol", CH, lens, tol); keep[L, tol] = rows
            sh = [hits(P, "ol", CH, lens, tol, random.Random(s))[0] for s in range(50)]
            pl = {w: hits(P, w, CH, lens, tol)[0] for w in plac}
            p = (1 + sum(x >= h for x in sh)) / 51
            print(f"| {'exact' if tol == 0 else '+-1 word'} | {h} | {sum(sh) / 50:.1f}, {max(sh)} | {p:.2f} | " + ", ".join(f"{w} {v} ({cnt[w]})" for w, v in pl.items()) + " |", flush=True)
        print()
    print("## Best matches (exact positions)\n\n| Folio | Paragraph words | ol at | Chant (Cantus id, genre) | Chant words | Lord at | Shared | F1 |\n|---|---:|---|---|---:|---|---:|---:|")
    allrows = [r for L in "AB" for r in keep[L, 0] if r[5]]
    allrows.sort(key=lambda r: (-r[0], -r[1]))
    for f, k, pg, ws, S, c in allrows[:8]:
        print(f"| {pg} | {len(ws)} | {', '.join(str(i + 1) for i in sorted(S))} | {c[5]} ({c[4]}) | {c[0]} | {', '.join(str(i + 1) for i in sorted(c[1]))} | {k} | {f:.2f} |")
    f, k, pg, ws, S, c = allrows[0]
    print(f"\n## Side by side: {pg} vs Cantus {c[5]}\n\n| # | Voynich | Chant |\n|---:|---|---|")
    for i in range(max(max(S), max(c[1])) + 3):
        a = ws[i] if i < len(ws) else ""; b = c[2][i] if i < len(c[2]) else ""
        a = f"**{a}**" if i in S else a; b = f"**{b}**" if i in c[1] else b
        print(f"| {i + 1} | {a} | {b} |")
    print("\nChant text:", " ".join(c[2]))
