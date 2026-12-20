"""T240 (exploratory): shape spread at word junctions and edge excess across the Bible languages.
Usage: t240_langs.py REPO BIBLES WORK DL"""
import html, random, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure, skeleton, wrap_into, words, mean_len, edge  # noqa: E402
from t239_chain import analyse  # noqa: E402

def tokens(path):
    raw = path.read_text(encoding="utf-8", errors="replace"); out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        for t in html.unescape(re.sub(r"<[^>]+>", " ", seg)).lower().split():
            w = "".join(c for c in t if unicodedata.category(c)[0] not in "PSNZC")
            if w: out.append(tuple(w))
    return out

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); bib = Path(sys.argv[2]); V = {L: structure(L) for L in "AB"}; skB = skeleton(V["B"]); vB = mean_len(words(V["B"]))
    rows, skipped = [], []
    for f in sorted(bib.glob("*.xml")):
        ws = tokens(f); chars = {c for w in ws for c in w}
        if len(ws) < 15000 or len(chars) > 80: skipped.append(f"{f.stem} ({len(ws):,} words, {len(chars)} chars)"); continue
        ws = ws[30000:60000] if len(ws) >= 60000 else ws[:30000]
        T = wrap_into(ws, skB, mean_len(ws[:20000]) / vB); n, real, nullm, p, *_ = analyse(T)
        rows.append((real - nullm, edge(T), f.stem, n, len(ws)))
        print(f"{f.stem}: S1 excess {real - nullm:+.3f}, edge {rows[-1][1]:+.3f}", file=sys.stderr, flush=True)
    va = [(L, analyse(V[L]), edge(V[L])) for L in "AB"]
    print("## T240 (exploratory): shape spread at word junctions across languages (B layout)\n")
    print("S1 excess = spread of the sorted first-glyph profiles after each end, minus a same-shape null (T239). Edge = end->start MI excess.\n")
    for L, r, e in va: print(f"- Voynich {L}: S1 excess {r[1] - r[2]:+.3f}, edge {e:+.3f}")
    print(f"\n{len(rows)} languages scored; {sum(r[0] >= .08 for r in rows)} reach S1 excess >= 0.08.\n\n| Rank | Language | S1 excess | Edge excess | Ends | Words |\n|---:|---|---:|---:|---:|---:|")
    for i, (s, e, name, n, nw) in enumerate(sorted(rows, reverse=True), 1): print(f"| {i} | {name} | {s:+.3f} | {e:+.3f} | {n} | {nw:,} |")
    print(f"\nSkipped (< 15,000 words or > 80 distinct characters): {', '.join(skipped)}\n")
