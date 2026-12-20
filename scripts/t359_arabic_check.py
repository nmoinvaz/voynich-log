"""T359: is T351's Arabic candidate (Voynich B, 200 merges, share 1.11) a language signal or what any glyph text gives under the Arabic model?
The T331 generator's B text (no language in it, seeds 7-9) is chunked and solved exactly as T351 solves the Voynich; its gain is set against the
Voynich's. Also scored: Voynich B under Arabic again with new seeds, so the candidate's own spread is known.
Usage: t359_arabic_check.py REPO BIBLES WORK DL OUT.md WORKERS"""
import collections, json, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t347_design_sweep as S  # noqa: E402
import t351_chunk_solve as M  # noqa: E402
from t346_decode import LM, bible_letters  # noqa: E402

MERGES, LANG, ARGS = 200, "Arabic", None


def gen_pages(path):
    d = json.loads(path.read_text()); by = collections.defaultdict(list)
    for p in d["base"]: by[p["page"]] += [tuple(w) for l in p["lines"] for w in l]
    return list(by.values())


def job(spec):
    name, src, seed = spec; repo, bib, dl, nd = ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"359-{name}-{seed}")
    text = bible_letters(bib, LANG, "tail"); lm = LM(text); pc = collections.Counter(zip(text, text[1:])); lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]
    pages = M.layout_pages(repo, "B") if src == "voynich" else gen_pages(nd / src)
    cp = M.chunk_pages(pages, MERGES); out = {}
    for order, pg in (("real", cp), ("shuffled", M.shuffle_words(cp, rnd))):
        seq, nt = M.stream(pg); s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False); out[order] = s
        if order == "real": out["text"] = "".join(lm.al[K[t]] if t >= 0 else "." for t in seq[:60])
    return dict(name=name, seed=seed, gain=out["real"] - out["shuffled"], text=out["text"])


def init(args, moves, restarts):
    global ARGS
    ARGS = args; S.init(args[:3], moves, restarts)


if __name__ == "__main__":
    repo, bib, dl, outp, workers = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6])
    nd = Path(__file__).resolve().parent.parent / "results/nulls"; ARGS = (repo, bib, dl, nd); S.RESTARTS = 8
    specs = [("Voynich B", "voynich", s) for s in (1, 2, 3)] + [(f"T331 generator B, seed {k}", f, 1) for k, f in ((7, "t331_B.json"), (8, "t331_B_s8.json"), (9, "t331_B_s9.json"))]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS)) as ex: rows = list(ex.map(job, specs))
    v = [r["gain"] for r in rows if r["name"] == "Voynich B"]; g = [r["gain"] for r in rows if r["name"] != "Voynich B"]; vm = sum(v) / len(v)
    verdict = ("explained-by-control: text with no language gains as much under the Arabic model" if max(g) >= .5 * vm else
               "candidate stands: the Voynich gains more than generated text under the Arabic model; next, read the decode")
    md = ["## T359: T351's Arabic candidate against generated text\n",
          f"Chunks from {MERGES} pair merges learned on each text; T351 solver (Rust, 8 restarts x {S.MOVES:,} moves), Arabic trigram model. "
          "Gain = score in real order minus words shuffled within page. T351's Arabic control gain was +0.0750, the Voynich B gain +0.0832.\n",
          "| Text | Seed | Gain | Decoded start |", "|---|---:|---:|---|"]
    md += [f"| {r['name']} | {r['seed']} | {r['gain']:+.4f} | `{r['text']}` |" for r in rows]
    md += ["", "- Rule, fixed before the run: explained-by-control if any generated text's gain reaches half the Voynich's mean gain; else the candidate stands.",
           f"- Voynich B mean gain {vm:+.4f}; generated texts {', '.join(f'{x:+.4f}' for x in g)}. Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
