"""T1799: scripts/heldout_junction_forecast.py's swapped split, with the manuscript in place of the planted target.

units: page lists and word counts per section, no scoring.
selftest: heldout.selftest().
manuscript SECTION: each candidate's gap on the section's odd-numbered pages after the first.
check SECTION: the same gaps from one five-seed heldout.cgap call each, against the stored ones.
The gate is scripts/heldout_junction_forecast.py SECTION swap, run unchanged by t1799_run.sh.
Usage: python3.14 -B -s scripts/t1799_run.py STEP [SECTION]"""
import hashlib, json, statistics, sys
from pathlib import Path
ARGS = sys.argv[1:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import heldout_junction_forecast as F  # noqa: E402
import heldout as H  # noqa: E402
import copyjunction as C  # noqa: E402

SEEDS = (21, 22, 23, 24, 25)


def emit(row):
    print(json.dumps(row), flush=True)


def candidate(mods, pages, beta):
    """heldout.cgap one seed at a time, so each seed's gap is kept."""
    vals, ref = [], None
    for s in SEEDS:
        mean, _, ref = H.cgap(mods, pages, beta, 1, (s,), swap=True)
        vals.append(mean)
    return dict(mean=statistics.mean(vals), spread=max(vals) - min(vals), seeds=vals), ref


def rounded(x):
    if isinstance(x, float): return round(x, 9)
    if isinstance(x, dict): return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, list): return [rounded(v) for v in x]
    return x


def manuscript(mods, sec):
    pages = H.manuscript(mods, sec)
    gaps, ref = {}, None
    for b in F.CANDS:
        gaps[f"{b:g}"], ref = candidate(mods, pages, b)
    redraw, one, two = (gaps[f"{b:g}"]["mean"] for b in F.CANDS)
    emit(rounded(dict(section=sec, D=redraw - min(one, two), ref_bits=ref, gaps=gaps)))


def check(mods, sec):
    """One heldout.cgap call with all five seeds, against the stored per-seed run."""
    stored = json.loads((HERE.parent / f"results/t1799/manuscript_{sec}.jsonl").read_text())
    pages = H.manuscript(mods, sec)
    same = True
    for b in F.CANDS:
        mean, spread, ref = H.cgap(mods, pages, b, 1, SEEDS, swap=True)
        g = stored["gaps"][f"{b:g}"]
        ok = rounded([mean, spread, ref]) == [g["mean"], g["spread"], stored["ref_bits"]]
        same = same and ok
        print(f"{sec} beta {b:g}: mean {mean:.9f}, spread {spread:.9f}, {'same' if ok else 'differs'}")
    if not same: sys.exit(1)


def units(mods):
    B = mods[2].B
    path = Path(B.RACINE) / "voynich_20261028/data/ZL3b-n.txt"
    out = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), sections={})
    for sec in "AB":
        kept = [p for p in B.lire_ivtff(str(path)) if p["langue"] == sec]
        pages = H.manuscript(mods, sec)
        assert [p["lignes"] for p in kept] == pages
        names = [p["folio"] for p in kept]
        row = dict(pages=len(pages))
        fit, test = H.halves(pages, swap=True)
        for part, got, folios in zip(("fit", "scored"), (fit, test), H.halves(names, swap=True)):
            ws = [w for p in got for l in p for w in l]
            row[part] = dict(folios=folios, words=sum(bool(w) for w in ws), unread=sum(w is None for w in ws),
                             lines=len(H.lines_of(got)))
        out["sections"][sec] = row
    emit(out)


if __name__ == "__main__":
    step = ARGS[0]
    mods = C.setup()
    if step == "units": units(mods)
    elif step == "selftest": H.selftest()
    elif step == "manuscript": manuscript(mods, ARGS[1])
    elif step == "check": check(mods, ARGS[1])
    else: sys.exit(f"unknown step {step}")
