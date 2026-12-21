"""T392 exploratory, after the homophonic control failed: does the CV-template profile tell languages apart without a cipher? Each
language's second half (plain letters) is ranked against the first-half references, in full and core modes. If plain halves find
their own language, the failure came from the homophonic key unsettling Sukhotin's split, not from the profile.
Usage: t392_explore.py REPO BIBLES WORK DL OUT.md"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t392_cv_language import HALF, SKIP, alphabetic, bible_u, norm, profile, rank  # noqa: E402

if __name__ == "__main__":
    bib, outp = Path(sys.argv[2]).resolve(), Path(sys.argv[5]); langs = {}
    for f in sorted(bib.glob("*.xml")):
        if f.stem.endswith("-tok") or f.stem in SKIP: continue
        ws = [w for w in (norm(x) for x in bible_u(bib, f.stem)) if w]
        if len(ws) >= 2 * HALF and alphabetic(ws): langs[f.stem] = ws
    md = ["## T392 exploratory: plain second halves against first-half references\n", "| Mode | Own first | Own top 3 | Misses |", "|---|---:|---:|---|"]
    for m in ("full", "core"):
        refs = {lg: profile(ws[:HALF], m) for lg, ws in langs.items()}; r = {}
        for lg, ws in langs.items():
            d = rank(profile(ws[HALF:2 * HALF], m)[0], refs); r[lg] = ([l for _, l in d].index(lg) + 1, d[0][1])
        miss = ", ".join(f"{lg} {k} ({b})" for lg, (k, b) in sorted(r.items()) if k > 1)
        md.append(f"| {m} | {sum(k == 1 for k, _ in r.values()) / len(r):.0%} | {sum(k <= 3 for k, _ in r.values()) / len(r):.0%} | {miss or '-'} |")
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
