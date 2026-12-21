"""T433: Hebrew with its five final letter forms folded. Can the word-halves solver read a Hebrew control, and then the Voynich?
Scribe's process tested: a Hebrew writer (a Jewish physician-astrologer is a realistic author of an herbal, astral and bath
book) enciphers word halves as in T423. The Hebrew control failed in T423 (16%), so Hebrew was never tested. Final forms make
five letters positional; folded (k m n p ts), with any non-Hebrew letters dropped, Hebrew has 22 letters.
Pipeline: T423's job unchanged (mdl segmenter, selected in T423 from Naibbe; trigram model; 8 restarts x 4M moves; same seeds),
run for Hebrew (should repeat T423's 16%) and Hebrew22.
Rule: Hebrew22 solvable if its control reads >= .60. If solvable: candidate if a Voynich layout's share >= .5 and >= .2 above
T423's best share there (A .31, B .24) and Timm's Hebrew22 share < .5; refuted if both layouts' shares < .5. If not solvable,
undecided: Hebrew stays untestable with this solver.
Usage: t433_hebrew22.py REPO BIBLES WORK DL OUTDIR"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t423_halves_solve as H  # noqa: E402

FOLD = str.maketrans("ךםןףץ", "כמנפצ")
HEB = set("אבגדהוזחטיכלמנסעפצקרשת")
BEST423 = {"A": .31, "B": .24}
ORIG = H.bible_letters


def letters(bib, lang, part):
    if lang != "Hebrew22": return ORIG(bib, lang, part)
    return "".join(c for c in ORIG(bib, "Hebrew", part).translate(FOLD) if c in HEB)


H.bible_letters = letters

if __name__ == "__main__":
    repo, bib, dl, od = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    H.S.RESTARTS = 8; H.ARGS = (repo, bib, dl); H.O.ARGS = H.ARGS; mx.setup(str(repo), str(dl)); od.mkdir(parents=True, exist_ok=True)
    rows, f = {}, open(od / "t433.jsonl", "w")

    def run(spec):
        r = H.job(spec); rows[spec] = r; f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
        print(spec, f"acc {r.get('acc', float('nan')):.3f} gain {r['gain']:+.4f}", file=sys.stderr, flush=True); return r

    print("Hebrew22 alphabet:", len(set(letters(bib, "Hebrew22", "tail"))), file=sys.stderr)
    heb, h22 = run(("control", "mdl", "Hebrew", "B")), run(("control", "mdl", "Hebrew22", "B"))
    md = ["## T433: Hebrew with final forms folded\n", f"Solver: T347 (Rust), {H.S.RESTARTS} restarts x {H.S.MOVES:,} moves, letter model order {H.S.ORDER}, mdl segmenter.\n",
          "| Control | Letters | Accuracy | Gain |", "|---|---:|---:|---:|",
          f"| Hebrew | {len(set(letters(bib, 'Hebrew', 'tail')))} | {heb['acc']:.0%} | {heb['gain']:+.4f} |",
          f"| Hebrew22 | {len(set(letters(bib, 'Hebrew22', 'tail')))} | {h22['acc']:.0%} | {h22['gain']:+.4f} |", ""]
    if h22["acc"] < .60:
        md.append("Verdict: undecided: the Hebrew22 control is not solvable (< .60); Hebrew stays untestable with this solver\n")
    else:
        sh = {L: run(("voynich", "mdl", "Hebrew22", L))["gain"] / h22["gain"] for L in "AB"}; tm = run(("timm", "mdl", "Hebrew22", "N"))["gain"] / h22["gain"]
        md += ["| Text | Share of the control's gain | Text (start) |", "|---|---:|---|"]
        md += [f"| Voynich {L} | {sh[L]:.2f} | `{rows[('voynich', 'mdl', 'Hebrew22', L)]['real']['text'][:50]}` |" for L in "AB"]
        md.append(f"| Timm | {tm:.2f} | `{rows[('timm', 'mdl', 'Hebrew22', 'N')]['real']['text'][:50]}` |")
        cand = [L for L in "AB" if sh[L] >= .5 and sh[L] - BEST423[L] >= .2]
        md.append("\nVerdict: " + (f"candidate: {', '.join(cand)}" if cand and tm < .5 else "refuted" if all(v < .5 for v in sh.values())
                                   else "undecided") + "\n")
    (od / "t433.md").write_text("\n".join(md)); print("\n".join(md))
