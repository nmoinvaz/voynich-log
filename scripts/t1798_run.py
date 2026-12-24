"""T1798: scripts/heldout_junction_forecast.py's procedure, on planted targets (gate) and on the manuscript.

units: page lists and word counts per section, no scoring.
selftest: heldout.selftest().
gate SECTION: planted targets at seeds 98 and 100, beta 0 and 2.
manuscript SECTION: the section's pages in place of the planted target.
Every step prints JSON or text to stdout.
Usage: python3.14 -B -s scripts/t1798_run.py STEP [SECTION]"""
import hashlib, json, os, statistics, sys
from pathlib import Path
ARGS = sys.argv[1:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import heldout_junction_forecast as F  # noqa: E402
import heldout as H  # noqa: E402
import copyjunction as C  # noqa: E402

GATE_BETAS, GATE_SEEDS = (0, 2), (98, 100)
BESIDE = {"A": (0,), "B": (0, 1.25)}
CANDS, SEEDS = F.CANDS, F.SEEDS


def emit(row):
    print(json.dumps(row), flush=True)


def candidate(mods, pages, beta):
    """heldout.cgap one seed at a time, so each seed's gap is kept."""
    vals, ref = [], None
    for s in SEEDS:
        mean, _, ref = H.cgap(mods, pages, beta, 1, (s,))
        vals.append(mean)
    return dict(mean=statistics.mean(vals), spread=max(vals) - min(vals), seeds=vals), ref


def difference(gaps):
    redraw, one, two = (gaps[f"{b:g}"]["mean"] for b in CANDS)
    return redraw - min(one, two)


def rounded(x):
    if isinstance(x, float): return round(x, 9)
    if isinstance(x, dict): return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, list): return [rounded(v) for v in x]
    return x


def gate(mods, sec):
    full = H.Scribe(mods, H.manuscript(mods, sec))
    for bt in GATE_BETAS:
        for ts in GATE_SEEDS:
            target = full.write(bt, 1, ts)
            gaps = {f"{b:g}": candidate(mods, target, b)[0] for b in CANDS}
            emit(rounded(dict(section=sec, beta=bt, seed=ts, D=difference(gaps), gaps=gaps)))


def manuscript(mods, sec):
    pages = H.manuscript(mods, sec)
    gaps, ref = {}, None
    for b in CANDS + BESIDE[sec]:
        gaps[f"{b:g}"], ref = candidate(mods, pages, b)
    emit(rounded(dict(section=sec, D=difference(gaps), ref_bits=ref, gaps=gaps)))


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
        for part, sl in (("fit", slice(0, None, 2)), ("scored", slice(1, None, 2))):
            ws = [w for p in pages[sl] for l in p for w in l]
            row[part] = dict(folios=names[sl], words=sum(bool(w) for w in ws), unread=sum(w is None for w in ws),
                             lines=len(H.lines_of(pages[sl])))
        out["sections"][sec] = row
    emit(out)


if __name__ == "__main__":
    step = ARGS[0]
    mods = C.setup()
    if step == "units": units(mods)
    elif step == "selftest": H.selftest()
    else: {"gate": gate, "manuscript": manuscript}[step](mods, ARGS[1])
