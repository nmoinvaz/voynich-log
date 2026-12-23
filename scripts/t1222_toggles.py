"""T1222: measured effect of each unstated convention on the six-arm B ranking and rhos.
Usage: t1222_toggles.py TABLES_CSV TEXT_DIR OUTDIR"""
import math, random, statistics, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1222_recount as R  # noqa: E402

NL = chr(10)


def pairs_across(lines):
    ws = [w for ln in lines for w in ln]
    return [(a[-1], b[0]) for a, b in zip(ws, ws[1:])]


def excess(pairs, reps, seed):
    rnd = random.Random(seed); xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]
    null = sum(R.mi_bits(list(zip(xs, rnd.sample(ys, len(ys))))) for _ in range(reps)) / reps
    return R.mi_bits(pairs) - null


def chars(lines):
    return [[tuple("".join(w)) for w in ln] for ln in lines]


def main(tables_csv, text_dir, outdir):
    R.priority()
    dist, ng, conc, qs = R.concentration_pass(tables_csv)
    c = [conc[t] for t in R.TABLES]; q = [qs[t] / 46 for t in R.TABLES]
    texts = {(t, s): R.read_text(Path(text_dir) / f"r_{t}_B_seed{s}.lines.jsonl") for t in R.TABLES for s in R.SEEDS}
    toggles = {
        "as_reviewed": lambda ln: excess(R.edge_pairs(ln), 20, 0),
        "pairs_across_line_breaks": lambda ln: excess(pairs_across(ln), 20, 0),
        "letters_not_glyphs": lambda ln: excess(R.edge_pairs(chars(ln)), 20, 0),
        "null_seed_1": lambda ln: excess(R.edge_pairs(ln), 20, 1),
        "null_200_reps": lambda ln: excess(R.edge_pairs(ln), 200, 0),
        "no_null_raw_mi": lambda ln: R.mi_bits(R.edge_pairs(ln)),
    }
    out = ["toggle,arm_order_high_to_low,rho_conc,rho_q,rho_conc_tied,verdict,medians"]
    for name, fn in toggles.items():
        med = [statistics.median(fn(texts[t, s]) for s in R.SEEDS) for t in R.TABLES]
        tied = c[:]; tied[5] = tied[4]
        rc, rq, rt = R.spearman(med, c), R.spearman(med, q), R.spearman(med, tied)
        verdict = "refuted" if rc <= .2 else "favored" if rc >= .8 and rc - rq >= .2 else "undecided"
        order = ">".join(t for _, t in sorted(zip(med, R.TABLES), reverse=True))
        out.append(f"{name},{order},{rc:+.4f},{rq:+.4f},{rt:+.4f},{verdict}," + " ".join(f"{m:+.4f}" for m in med))
        print(out[-1], flush=True)
    # concentration toggles, edge excess as reviewed
    base = [statistics.median(excess(R.edge_pairs(texts[t, s]), 20, 0) for s in R.SEEDS) for t in R.TABLES]
    tabs = R.load_tables(tables_csv)
    import csv
    suffix = {t: [] for t in R.TABLES}
    for r in csv.DictReader(open(tables_csv, encoding="utf-8-sig")):
        role, tb, _ = r["code"].split("_")
        if role == "suffix": suffix[tb].append(r["glyphs"])
    variants = {"concentration_as_reviewed": tabs, "concentration_with_suffix_spellings": {t: tabs[t] + suffix[t] for t in R.TABLES}}
    for name, tb in variants.items():
        d = R.openings(tb); allg = set().union(*(set(x) for x in d.values()))
        cc = [R.concentration(d[t], len(allg)) for t in R.TABLES]
        out.append(f"{name},,{R.spearman(base, cc):+.4f},,,," + " ".join(f"{x:.6f}" for x in cc)); print(out[-1])
    first_letter = {t: [s[0] for s in tabs[t]] for t in R.TABLES}
    d = {t: {} for t in R.TABLES}
    for t in R.TABLES:
        for s in tabs[t]:
            d[t][s[0]] = d[t].get(s[0], 0) + 1
    allg = set().union(*(set(x) for x in d.values()))
    cc = [R.concentration(d[t], len(allg)) for t in R.TABLES]
    out.append(f"concentration_first_letter_not_glyph,,{R.spearman(base, cc):+.4f},,,," + " ".join(f"{x:.6f}" for x in cc)); print(out[-1])
    Path(outdir).mkdir(parents=True, exist_ok=True)
    with open(Path(outdir) / "toggles.csv", "w", encoding="utf-8", newline=NL) as f: f.write(NL.join(out) + NL)


if __name__ == "__main__":
    main(*sys.argv[1:4])
