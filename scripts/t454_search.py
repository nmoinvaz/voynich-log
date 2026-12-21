"""T454, exploratory, after control (a) failed: is it the search or the profiles? Control (a) again with 200 starts.
Usage: t454_search.py REPO BIBLES WORK DL OUTDIR"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t454_tironian as t  # noqa: E402

if __name__ == "__main__":
    t.mx.setup(sys.argv[1], sys.argv[4]); repo, dl, out = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5])
    bib = [t.abbreviate(w, True) for w in map(t.norm, t.bible(dl, "Latin")) if w]
    lens = {L: [len(ws) for lang, _, ws, _, _ in t.zl_lines(repo) if lang == L] for L in "AB"}
    lines = ["## T454 exploratory: control (a) with a wider search", "", "| Size | Starts | Recovered of 30 | S | Starts at the best |", "|---|---:|---:|---:|---:|"]
    for L in "AB":
        src = t.cut(bib[t.HELD:], lens[L]); used = sum(map(len, src))
        ref = t.profile(t.cut(bib[:t.HELD] + bib[t.HELD + used:], lens[L], True))
        for t.STARTS in (10, 200):
            _, r = t.recover(src, ref, t.SEED)
            lines.append(f"| {L} | {t.STARTS} | {r['recovered']:.0%} | {r['S']:.3f} | {r['starts_at_best']} |")
    (out / "t454_search.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
