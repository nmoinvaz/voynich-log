"""T1811: t1809_decode's two uses solved by gibbs_t1801. Interfaces: results/t1811/plan.md.

Usage (from the worktree root; DL is ~/Source/voynich-log/dl):
  t1811_gibbs.py bench TARGET --repo REPO --bibles BIBLES --dl DL --gibbs BIN --out DIR [options]
  t1811_gibbs.py voynich --section S --language A|B --repo REPO --bibles BIBLES --dl DL --gibbs BIN [options]
Nothing printed holds cipher or manuscript text."""
import argparse, hashlib, json, os, sys, types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1809_decode as D  # noqa: E402
argv, sys.argv = sys.argv, sys.argv[:1] + ["."] * 8  # modules t420 imports read paths from argv on import
import t1801_run as G  # noqa: E402
sys.argv = argv


def train_text(name, bibles, dl):
    if name == "bible":
        return D.T.R.bible_letters(Path(bibles), "Latin", "tail")
    return D.M.domain_letters(str(dl), name == "domain-folded")


def build(words, train, splits=None):
    """gibbs_t1801's problem over the readable words, and which words those are."""
    ok = [D.readable(w) for w in words]
    ctx = types.SimpleNamespace(alphabet="".join(sorted(set(train))), train=train)
    kept = [w for w, o in zip(words, ok) if o]
    glyphs = len({g for w in kept for g in w})
    if splits:
        fit, options, q = [u for u, o in zip(splits, ok) if o], lambda w: [w], None
    else:
        fit, options, q = kept, G.L.options, G.Q_TWO
    return G.problem(ctx, fit, options, lambda u: u[0], G.glyph_count, glyphs, q, None, None), ok


def run(prob, a):
    """Every restart of every seed; returns the one with the highest joint and a row per restart."""
    jobs = [(s, r) for s in a.seeds for r in range(a.restarts)]

    def one(job):
        seed, restart = job
        body = G.text(prob, a.sweeps, a.t0, a.hold, a.greedy, G.restart_seed(a.tag, seed, restart), swaps=a.swaps)
        return G.binary("solve", body)

    with ThreadPoolExecutor(a.workers) as ex:
        runs = list(ex.map(one, jobs))
    best = max(range(len(runs)), key=lambda i: runs[i]["joint"])
    rows = [dict(seed=s, restart=r, joint=g["joint"]) for (s, r), g in zip(jobs, runs)]
    return runs[best], rows[best], rows


def reading(words, ok, prob, got):
    """Per word, its [glyphs, letter] units; a word left out of the problem keeps its glyphs with blank letters."""
    splits = iter([prob["types"][t][got["choice"][t]] for t in prob["words"]])
    letter = lambda u: prob["alphabet"][got["key"][u]]
    out = [[[prob["labels"][u][1], letter(u)] for u in next(splits)] if o else [[g, ""] for g in w] for w, o in zip(words, ok)]
    assert ["".join(g for g, _ in w) for w in out] == ["".join(w) for w in words]
    return out


def solve(words, train, a, splits=None):
    G.BIN = a.gibbs.resolve()
    prob, ok = build(words, train, splits)
    got, kept, rows = run(prob, a)
    return dict(prob=prob, got=got, kept=kept, rows=rows, reading=reading(words, ok, prob, got))


def meta(a, out):
    keep = ("lm", "seeds", "restarts", "sweeps", "t0", "hold", "greedy", "swaps", "tag")
    prob, got = out["prob"], out["got"]
    return dict({k: getattr(a, k) for k in keep}, backend="gibbs", order=3, alpha=G.ALPHA, p_end=G.P_END, q=prob["q"],
                gibbs_sha256=hashlib.sha256(a.gibbs.read_bytes()).hexdigest(), reported=got["joint"],
                kept=dict(seed=out["kept"]["seed"], restart=out["kept"]["restart"]), joints=[r["joint"] for r in out["rows"]],
                units=len(got["letters"]), unit_types=sum(c >= 0 for c in got["key"]))


def parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("bench", "voynich"))
    ap.add_argument("target", nargs="?", help="bench: a cipher name, with or without _noisy")
    for k in ("--repo", "--bibles", "--dl"):
        ap.add_argument(k, required=True, type=Path)
    ap.add_argument("--gibbs", type=Path, default=os.environ.get("VOYNICH_GIBBS"), help="gibbs_t1801 binary (or VOYNICH_GIBBS)")
    ap.add_argument("--lm", choices=D.LMS, default="bible", help="training text of the binary's trigram model")
    ap.add_argument("--seeds", type=int, nargs="+", default=list(G.SEEDS2))
    ap.add_argument("--restarts", type=int, default=G.RESTARTS, help="per seed")
    ap.add_argument("--sweeps", type=int, default=1000)
    ap.add_argument("--t0", type=float, default=5)
    ap.add_argument("--hold", type=int, default=G.HOLD)
    ap.add_argument("--greedy", type=int, default=G.GREEDY)
    ap.add_argument("--swaps", type=int, default=G.SWAPS)
    ap.add_argument("--tag", default="blind", help="part of every restart seed")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--splits", type=Path, help="bench: pin the word splits of a unit record file (checks only)")
    ap.add_argument("--out", type=Path, help="bench: output folder; voynich: default DL/t1809_readings")
    ap.add_argument("--section", help="consensus section code, e.g. H herbal, B biological, S stars, P pharmaceutical")
    ap.add_argument("--language")
    ap.add_argument("--consensus", type=Path, help="voynich: default DL/t1802_consensus/consensus.tsv")
    return ap


def main(args=None):
    ap = parser()
    a = ap.parse_args(args)
    if not a.gibbs: ap.error("--gibbs or VOYNICH_GIBBS is required")
    a.gibbs = Path(a.gibbs)
    if a.mode == "bench" and not (a.target and a.out): ap.error("bench needs TARGET and --out")
    if a.mode == "voynich" and not (a.section and a.language): ap.error("voynich needs --section and --language")
    if a.mode == "voynich" and a.splits: ap.error("--splits is for bench")
    repo, bib, dl = (p.resolve() for p in (a.repo, a.bibles, a.dl))
    D.mx.setup(str(repo), str(dl))
    train = train_text(a.lm, bib, dl)
    if a.mode == "bench":
        lines = D.bench_lines(dl, a.target)
        words = [w for ln in lines for w in ln]
        splits = D.split_units(a.splits, words) if a.splits else None
        out = solve(words, train, a, splits)
        name, folder, info = a.target, a.out, meta(a, out)
        path = folder / f"{name}.guess.jsonl"
        D.write_guess(path, D.relines(out["reading"], lines))
    else:
        source = a.consensus or dl / "t1802_consensus/consensus.tsv"
        loci, lines, count = D.voynich_lines(source, a.section, a.language)
        out = solve([w for ln in lines for w in ln], train, a)
        name = f"{a.section.replace(' ', '-')}_{a.language}_gibbs_{a.lm}_s{'-'.join(map(str, a.seeds))}"
        folder, info = a.out or dl / "t1809_readings", dict(meta(a, out), counts=count)
        path = folder / f"{name}.jsonl"
        D.write_readings(path, loci, D.relines(out["reading"], lines))
    (folder / f"{name}.meta.json").write_text(json.dumps(info) + "\n")
    (folder / f"{name}.state.txt").write_text(out["got"]["report"])
    print(json.dumps(dict(written=path.name, reported=info["reported"], units=info["units"], unit_types=info["unit_types"])))
    return out


if __name__ == "__main__":
    main()
