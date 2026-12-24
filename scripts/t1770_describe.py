"""T1770 descriptive checks; they decide nothing.
Usage: t1770_describe.py REPO BIBLES WORK DL OUT.md"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t346_decode as D  # noqa: E402
import t347_design_sweep as S  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t392_cv_language import SKIP, alphabetic, norm  # noqa: E402
from t1770_reader import fixed_bible_u  # noqa: E402


def cleaned(reader, bib, lang):
    return [w for w in (D.clean(x) for x in reader(bib, lang)) if w]


if __name__ == "__main__":
    bib, outp = Path(sys.argv[2]).resolve(), Path(sys.argv[5])
    md = ["## T1770 descriptive checks\n", "### Solver languages: the joined letter string\n",
          f"The solver joins words, then splits after {D.HOLD:,} of them into head (test text) and tail (letter model).\n",
          "| Language | Words old / fixed | Same letter string | Head letters old / fixed | Letters crossing the split |", "|---|---|---|---|---:|"]
    same = []
    for lang in S.LANGS:
        a, b = cleaned(bible_u, bib, lang), cleaned(fixed_bible_u, bib, lang)
        if a == b: same.append(lang); continue
        x, y = sum(map(len, a[:D.HOLD])), sum(map(len, b[:D.HOLD]))
        md.append(f"| {lang} | {len(a):,} / {len(b):,} | {'yes' if ''.join(a) == ''.join(b) else 'NO'} | {x:,} / {y:,} | {y - x:,} |")
    md.append(f"\nSame word list under both readers: {', '.join(same)}.\n")
    md += ["### Language selection\n", "| Words needed | Picked old | Picked fixed | Only old | Only fixed |", "|---:|---:|---:|---|---|"]
    counts = {}
    for p in sorted(bib.glob("*.xml")):
        if p.stem in SKIP: continue
        got = []
        for reader in (bible_u, fixed_bible_u):
            ws = [w for w in (norm(x) for x in reader(bib, p.stem)) if w]
            got.append((len(ws), bool(alphabetic(ws))))
        counts[p.stem] = got
        print(p.stem, file=sys.stderr, flush=True)
    for need in (40000, 50000, 80000):
        a, b = ({k for k, v in counts.items() if v[i][0] >= need and v[i][1]} for i in (0, 1))
        md.append(f"| {need:,} | {len(a)} | {len(b)} | {', '.join(sorted(a - b)) or 'none'} | {', '.join(sorted(b - a)) or 'none'} |")
    md.append("\nT1767, T1768 and T1769 pick at 40,000; T411 at 50,000; T392 at 80,000.\n")
    outp.write_text("\n".join(md), encoding="utf-8"); print("\n".join(md))
