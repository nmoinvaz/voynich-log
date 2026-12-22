"""Third reading and unanimous opening classes. See results/t651/plan.md."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
from random import Random
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t637_openings as gc
import t644_position as pos
from t644_position import ex, study, row, table

PAIR = ("q", "ch")
TARGET = 63


def keyed(path):
    # Retain locus identifiers that are absent from the paragraph reader.
    data = pos.load(path)
    meta, loci = gc.iv.read(path)
    groups = {"A": [], "B": []}
    by_key = {}
    promoted = set()
    for loc in loci:
        page = loc["page"]
        lang = meta.get(page, {}).get("L")
        if lang not in groups or not loc["ltype"].startswith("P"):
            continue
        tokens = ["".join(t) for t in loc["toks"]]
        good = [i for i, w in enumerate(tokens) if re.fullmatch("[a-z]+", w)]
        if not good:
            continue
        key = page, loc["num"]
        if key in by_key:
            raise ValueError("duplicate paragraph locus")
        if good[0]:
            promoted.add(key)
        by_key[key] = gc.shares.old.vx.glyphs(tokens[good[0]])[0]
        paras = groups[lang]
        if not paras or paras[-1][0][0] != page or loc["pstart"]:
            paras.append([])
        paras[-1].append(key)
    ids = groups["A"] + groups["B"]
    for (glyphs, page, _), keys in zip(data, ids, strict=True):
        if keys[0][0] != page or glyphs != [by_key[k] for k in keys]:
            raise ValueError(f"locus openings disagree with paragraph reader on {page}")
    classes = {k: (g if g in PAIR else "other") for k, g in by_key.items()}
    return data, ids, classes, promoted


def outcome(keys, zl, it, gc_map):
    if any(k not in it or k not in gc_map for k in keys):
        return "missing"
    if any(not (zl[k] == it[k] == gc_map[k]) for k in keys):
        return "different"
    return "kept"


def fixture(mutation):
    with redirect_stdout(StringIO()):
        ex.demo()
    pos.fixture("")
    keys = [("f1r", i) for i in (1, 2, 3)]
    a = dict(zip(keys, ["q", "other", "ch"]))
    b, c = a.copy(), a.copy()
    del b[keys[1]]
    c[keys[2]] = "q"
    if mutation == "locus":
        b = a.copy()
    results = [outcome(keys, a, a, a), outcome(keys, a, b, c), outcome(keys, a, a, c)]
    if results != ["kept", "missing", "different"]:
        raise ValueError("locus fixture failed")


def score(paras, ref=None):
    if ref is None:
        ref = study.tails(ex.joint(paras))
    f, r = ex.totals(paras)
    pf = ref[0][f]
    # Only the exact conditional tail and raw distances are requested.
    obs, den, masses, _ = pos.stats(paras, {})
    dist = pos.orientation(masses)
    po = Fraction(sum(m for k, m in dist.items() if k >= f), sum(dist.values()))
    totals = obs.sum(axis=0).tolist()
    if totals[:2] != [f, f-r]:
        raise ValueError("opening counts disagree")
    d = totals[1:]
    rates = [Fraction(n, k) for n, k in zip(d, den.sum(axis=0).tolist())]
    hit = max(pf, po) < Fraction(1, 100) and rates[0] > max(rates[1:])
    return hit, f, r, pf, po, d, rates


def calibrate(paras, mutation):
    rng = Random(651)
    ref = study.tails(ex.joint(paras))
    tables = ex.conditional_tables(paras, "forward")
    if not tables[0].get(TARGET):
        raise ValueError("unreachable forward target")
    hits = false = 0
    for _ in range(20):
        base = study.shuffled(paras, rng)
        false += score(base, ref)[0]
        plant = ex.condition(base, "forward", TARGET, tables, rng)
        if mutation == "plant":
            plant = base
        study.check(paras, plant, "forward", TARGET)
        hits += score(plant, ref)[0]
    table("GC2a calibration", "Target Plants-found Unplanted-flagged")
    row(TARGET, f"{hits}/20", f"{false}/20")
    if hits < 18 or false > 1:
        raise SystemExit("GC calibration failed. Observed scores withheld.")


def main(repo, dl, mutation):
    fixture(mutation)
    gc.shares.old.vx.setup(repo, dl)
    folder = repo / "voynich_20261028/data"
    zl, ids, zmap, _ = keyed(folder / "ZL3b-n.txt")
    zcheck = score(pos.encode(zl, PAIR))
    _, f, r, _, _, d, _ = zcheck
    if mutation == "reverse":
        f, r = r, f
    if (f, r, d) != (63, 23, [40, -1, 3]):
        raise ValueError("ZL reference differs")
    print("# T651 · Third transcription and unanimous openings")
    print("\nZL reference, synthetic enumeration and locus checks passed.")
    conversion = gc.mapping.tables()["GC"]
    native = dl / "ivtff/GC2a-n.txt"
    gc.fixture(conversion)
    _, surviving = gc.inspect_gc(native, conversion)
    with TemporaryDirectory(dir=gc.RESULTS / "t651") as tmp:
        path = Path(tmp) / "GC-eva.txt"
        gc.iv.render(native, conversion, path)
        gc.gc_lines(path, surviving)
        data, gids, gmap, promoted = keyed(path)
    encoded = pos.encode(data, PAIR)
    calibrate(encoded, mutation)
    _, _, imap, _ = keyed(folder / "IT2a-n.txt")
    labels = [outcome(keys, zmap, imap, gmap) for keys in ids]
    subset = [p for p, label in zip(zl, labels) if label == "kept"]
    counts = Counter(labels)
    table("ZL agreement by paragraph", "All Missing Different Dropped Kept")
    row(len(ids), counts["missing"], counts["different"], len(ids)-len(subset), len(subset))
    promotions = Counter()
    for keys, text in zip(gids, encoded, strict=True):
        for i in range(len(text)-1):
            if text[i:i+2] == "qc":
                promotions[keys[i] in promoted, keys[i+1] in promoted] += 1
    if sum(promotions.values()) != ex.totals(encoded)[0]:
        raise ValueError("promoted opening count mismatch")
    table("GC2a forward pairs by promoted word", "Neither Upper-only Lower-only Both")
    row(promotions[False, False], promotions[True, False], promotions[False, True], promotions[True, True])
    table("Within paragraphs", "Reading Paragraphs Above Below F Reverse p-F p-orientation D1 D2 D3 Rate1 Rate2 Rate3")
    for xy in (PAIR, ("o", "q"), ("d", "q")):
        for name, stream in (("ZL3b", zl), ("GC2a", data), ("ZL-agree", subset)):
            hit, f, r, pf, po, d, rates = score(pos.encode(stream, xy))
            row(name, len(stream), *xy, f, r, f"{float(pf):.8g}", f"{float(po):.8g}",
                *d, *(f"{float(v):.7f}" for v in rates))
            if xy == PAIR and name == "GC2a":
                verdict = "Replicated" if hit else "Failed" if pf > Fraction(1, 20) else "Partial"
    print(f"\n{verdict}.")


if __name__ == "__main__":
    mutation = next((s.split("=")[1] for s in sys.argv if s.startswith("--mutate=")), "")
    main(Path(sys.argv[1]), Path(sys.argv[4]), mutation)
