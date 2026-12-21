"""T434a2 (exploratory, designed after T434a was scored): where the lookahead result holds and what writes like it.

1. Subsets. Greedy and threshold pours scored on the A, B and quire T (f103-f116) pairs only, beside the Voynich's own G
   there, to see whether each subset's CI excludes the greedy value (power per subset).
2. Human handwritten gibberish (Gaskell and Bowern 2022: 38 volunteers' handwritten pages, transcribed with their line
   breaks; pages split at the '____' rows). People inventing text at the pen: do their breaks know the next word?
3. Timm's own lines again, with the page means taken over 29-line pages, plus Timm poured greedily for reference.
No decision rule: descriptive.

Usage: t434a2_lookahead_checks.py REPO BIBLES WORK DL OUT_DIR
"""
import random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402


def gibberish(dl):
    lines, pages = [], []
    for f in sorted((Path(dl) / "gaskell/gib").glob("*.txt")):
        pg = 0
        for raw in open(f, encoding="utf-8", errors="replace"):
            if re.match(r"\s*_{3,}", raw): pg += 1; continue
            ws = re.findall(r"[^\W\d_]+", raw.lower())
            if ws: lines.append(ws); pages.append((f.stem, pg))
            else: lines.append([]); pages.append((f.stem, pg, "blank", len(lines)))
    idx = [i for i in range(len(lines) - 1) if pages[i] == pages[i + 1] and len(lines[i]) >= 2 and len(lines[i + 1]) >= 2]
    return lines, pages, idx


if __name__ == "__main__":
    repo, bibles, dl, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5])
    streams = {"Latin": T.bible_words(bibles, "Latin"), "Italian": T.bible_words(bibles, "Italian"), "German": T.bible_words(bibles, "German"),
               "Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo)}
    md = ["## T434a2 (exploratory): lookahead by subset, in human gibberish and in Timm's own lines\n",
          "G as in T434a (greedy filling about +0.5, no lookahead 0). Pours: the five T434a streams, scored on the subset's pairs only.\n"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); idx = A.eligible(L); pages = [l["page"] for l in L]; words = [l["words"] for l in L]
        pw = {(n, m): A.pour(L, st, random.Random(A.SEED + len(n)), m) for n, st in streams.items() for m in ("greedy", "threshold")}
        md += [f"### {v}\n", "| Subset | Pairs | Voynich G (95% CI) | Greedy pours: median G, lowest CI lower bound | Threshold pours: median G |", "|---|---:|---|---|---:|"]
        subsets = {"A": lambda l: l["lang"] == "A", "B": lambda l: l["lang"] == "B", "quire T": lambda l: l["quire"] == "T",
                   "B without quire T": lambda l: l["lang"] == "B" and l["quire"] != "T", "herbal (I=H)": lambda l: l["ill"] == "H"}
        for name, f in subsets.items():
            sub = [i for i in idx if f(L[i])]; rnd = random.Random(A.SEED)
            sv = A.gstat(A.rows_from(words, pages, sub), rnd)
            g = [A.gstat(A.rows_from(pw[(n, "greedy")], pages, sub), rnd) for n in streams]
            t = [A.gstat(A.rows_from(pw[(n, "threshold")], pages, sub), rnd) for n in streams]
            md.append(f"| {name} | {sv['n']} | {A.fmt(sv)} | {statistics.median(s['G'] for s in g):+.3f}, {min(s['lo'] for s in g):+.3f} | "
                      f"{statistics.median(s['G'] for s in t):+.3f} |")
        md.append("")
    gl, gp, gi = gibberish(dl); rnd = random.Random(A.SEED)
    sg = A.gstat(A.rows_from(gl, gp, gi), rnd); eg = A.elasticity(gl, gp, gi)
    per_writer = {}
    for i in gi: per_writer.setdefault(gp[i][0], []).append(i)
    tr, te = A.native_rows(T.timm_lines(repo), 29); st = A.gstat(tr, rnd)
    md += ["### Texts in their own lines\n", "| Text | Pairs | G (95% CI) | beta x1 | beta x2 | Elasticity |", "|---|---:|---|---:|---:|---:|",
           f"| Human handwritten gibberish, {len(per_writer)} writers | {sg['n']} | {A.fmt(sg)} | {sg['b1']:+.3f} | {sg['b2']:+.3f} | {eg:+.2f} |",
           f"| Timm, own 29-line pages | {st['n']} | {A.fmt(st)} | {st['b1']:+.3f} | {st['b2']:+.3f} | {te:+.2f} |"]
    lens = [T.width(l) for l in gl if l]; md.append(f"\nGibberish line length: median {statistics.median(lens)} letters, "
                                                     f"IQR {sorted(lens)[len(lens) // 4]}-{sorted(lens)[3 * len(lens) // 4]}; "
                                                     f"Timm: median {statistics.median(T.width(l) for l in T.timm_lines(repo) if l)}.")
    (outd / "t434a2.md").write_text("\n".join(md)); print("\n".join(md))
