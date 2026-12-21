"""T441b2 (exploratory): can a word-for-word class code (a priori language) make the Voynich's local word reuse?

Scribe's process tested: the writer turns each word of a text into the code word of its idea, as in Wilkins' or Beck's systems,
where synonyms share one code ("to think" and "to cogitate", Beck 1657, per Tiltman 1967). Such a code repeats words only where
the source text repeats an idea, so its local reuse is the source language's. The Voynich's mid-frequency words recur inside 8-word
windows beyond page shuffling far more than languages (F055: A 1.19, B 1.64; languages .77-1.12; Timm's copying generator 1.40).
Exploratory: the Voynich's values were known (F055) before this test was written; the new part is the coded controls.
Measure: T062's ratio = share of repeats of mid-frequency types (5-99 tokens) inside the same 8-word window, over the same after
10 within-page shuffles. A one-to-one word code (Roget codes, Beck numbers, any cipher of whole words) gives exactly the source's
value, so the test needs a code that merges words: Roget heads as words (every word of a head one code, its inflection kept as
the ending), the strongest synonym merging Roget's 1,000 ideas allow.
Texts: KJV English, Latin, Italian, German, Finnish, Vietnamese; the merged-head code of the KJV; Timm & Schinner's generator.
Sizes: A-like 11,200 tokens in 100-token pages, B-like 23,000 in 280-token pages; five stretches per Bible text.
Rule, fixed before running. Control (phase "controls"): Timm's ratio must exceed the highest natural ratio at size A (the measure
sees copying); else control-failed. Voynich (phase "score", real pages; ZL, IT2a x A, B): "a class code reaches" if the cell's
ratio <= the highest merged-code ratio at its size in all four cells; "beyond a class code" if above it in all four; otherwise
undecided.
Usage: t441b2_code_bunching.py REPO BIBLES WORK DL OUT.md {controls|score}"""
import collections, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t062_burst import ratio  # noqa: E402
from t227_228 import bible_u, norm  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t441b_taxonomy import CLOSE, FUNC, SIZES, lookup, pages_of, roget, stretches  # noqa: E402

NATURAL = ["English", "Latin", "Italian", "German", "Finnish", "Vietnamese"]


def merged_heads(ws, dl):
    wh, _ = roget(dl); out = []
    for w in ws:
        lem, suf = (None, "") if w in FUNC else lookup(w, wh)
        out.append(("H%d" % wh[lem], CLOSE[suf]) if lem else (w,))
    return out


if __name__ == "__main__":
    repo, bib, dl, outp, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), sys.argv[6]
    texts = {n: (norm(bible_u(bib, n)) if n == "Latin" else bible_u(bib, n)) for n in NATURAL}
    code = merged_heads(texts["English"], dl)
    texts["Roget heads as words (KJV, synonyms merged)"] = code
    texts["Timm & Schinner generator"] = [w for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split() if w.isalpha()]
    md = ["## T441b2 (exploratory): local word reuse of a synonym-merging class code\n",
          f"Merged code: {len(set(code)):,} code words for {len(set(texts['English'])):,} KJV word types.\n",
          "| Text | Size | Stretches | Ratio mean | Ratio range |", "|---|---|---:|---:|---:|"]
    hi = {}
    for size, (n, psz) in SIZES.items():
        res = {}
        for name, ws in texts.items():
            st = stretches(ws, n)
            if not st: continue
            q = [ratio(pages_of(s, psz))[2] for s in st]; res[name] = q
            md.append(f"| {name} | {size} | {len(q)} | {statistics.mean(q):.2f} | {min(q):.2f} to {max(q):.2f} |")
            print(name, size, file=sys.stderr, flush=True)
        hi[size] = (max(x for k in NATURAL for x in res[k]), max(res["Roget heads as words (KJV, synonyms merged)"]), res.get("Timm & Schinner generator"))
    ok = hi["A"][2] is not None and max(hi["A"][2]) > hi["A"][0]
    md.append("")
    for size, (nat, cod, tm) in hi.items():
        md.append(f"Size {size}: highest natural {nat:.2f}; highest merged code {cod:.2f}; Timm {', '.join(f'{x:.2f}' for x in tm) if tm else '-'}.")
    md.append(f"\nControl (Timm above every natural stretch at size A): {'pass' if ok else 'FAIL'}.\n")
    if phase == "score" and ok:
        md += ["| Voynich | Pages | Ratio | Cell |", "|---|---:|---:|---|"]; cells = []
        for k, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
            L = lines(repo / f"voynich_20261028/data/{f}.txt")
            for lg in "AB":
                pg = collections.OrderedDict()
                for l in L:
                    if l[0] == lg: pg.setdefault(l[1], []).extend("".join(w) for w in l[2])
                q = ratio(list(pg.values()))[2]; cell = "within code" if q <= hi[lg][1] else "beyond code"; cells.append(cell)
                md.append(f"| {k} {lg} | {len(pg)} | {q:.2f} | {cell} |")
        verdict = ("a class code reaches" if set(cells) == {"within code"} else "beyond a class code" if set(cells) == {"beyond code"} else "undecided")
        md.append(f"\nVerdict (exploratory): {verdict}.")
    elif phase == "score":
        md.append("Verdict: control-failed; the Voynich was not scored.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
