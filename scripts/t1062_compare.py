"""Judge the T1062 recount against T817's published numbers.

usage: t1062_compare.py DL RUNDIR OUTDIR
RUNDIR holds cells.csv and seeds.csv from t1062_recount.py.
"""
import csv
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1010_recount as earlier  # numpy's default_rng stream, rebuilt for T1010
import t1062_recount as mine

ROOT = HERE.parent
README = "results/t817/README.md"
# reading: README row, score file, key path, the reviewed null's stream label
CELLS = {
    "zl_certain": ("| ZL, certain spaces only", "t817", ["certain spaces"], "817 null certain spaces"),
    "zl_joined": ("| ZL, doubtful spaces joined", "t817", ["doubtful spaces joined"],
                  "817 null doubtful spaces joined"),
    "it2a_all": ("| IT2a, all pairs", "t817", ["IT2a, all pairs"], "817 null IT2a, all pairs"),
    "zl_all": ("| ZL, all pairs", "t806", ["B", "ZL"], "806 ZL null B"),
}
TOGGLES = [
    ("Alternative reading [a:b]", "alt", "last"),
    ("Apostrophes inside a word", "apos", "keep"),
    ("Word with nothing left once marks are dropped", "emptied", "vanish"),
    ("Unread word", "unread", "remove"),
    ("Benched gallows", "bench", "chsh"),
    ("@nnn; code", "code", "chars"),
    ("<~>", "tilde", "space"),
    ("Drawing gap at a line's start or end", "edgegap", "yes"),
    ("Whitespace in the text", "space", "drop"),
    ("Paragraph-first line", "parfirst", "firstline"),
    ("Exchange cell", "cell", "page-first"),
    ("Line-position means: pooled over", "pos", "page"),
    ("Line-position means: taken from", "posfrom", "all"),
    ("Pages outside f<n>r/v (fRos)", "pages", "rv"),
]


def published():
    lines = (ROOT / README).read_text(encoding="utf-8").splitlines()
    scores = {t: json.loads((ROOT / f"results/{t}/score.json").read_text(encoding="utf-8"))
              for t in ("t817", "t806")}
    out = {}
    for name, (label, task, path, _) in CELLS.items():
        number, row = next((n, r) for n, r in enumerate(lines, 1) if r.startswith(label))
        f = [c.strip() for c in row.strip("|").split("|")]
        full = scores[task]
        for key in path:
            full = full[key]
        out[name] = {"line": number, "eligible": f[1].replace(",", ""), "pairs1": f[2].replace(",", ""),
                     "E1": f[3], "E2": f[4], "E3": f[5], "D": f[6], "p": f[7], "full": full}
    return out


def shown(value, key):
    """The README's form of a number: 3 decimals, sign kept, no leading zero."""
    text = f"{value:.3f}".replace("0.", ".", 1)
    return text if key == "p" or text.startswith("-") else "+" + text


def judge(cells, pub):
    rows = []
    for name, want in pub.items():
        got = cells[name]
        for key in ("eligible", "pairs1", "E1", "D", "E2", "E3", "p"):
            recount = got[key] if key in ("eligible", "pairs1") else shown(float(got[key]), key)
            same = recount == want[key]
            judged = key in ("eligible", "pairs1", "E1", "D")
            rows.append({"reading": name, "quantity": key, "published": want[key], "recount": recount,
                         "unrounded": "" if key in ("eligible", "pairs1") else got[key],
                         "result": ("pass" if same else "fail") if judged else
                                   ("same" if same else "differs"),
                         "where": f"{README}:{want['line']}"})
    return rows


def reviewed_draws(table, label):
    """This recount's words and statistic under the reviewed script's own 999 exchanges."""
    rng = earlier.PCG64(random.Random(label).getrandbits(64))
    order = sorted(range(len(table.cell)), key=table.cell.__getitem__)
    values = [table.y[i] for i in order]
    cell = table.cell
    null, y = [], [0.0] * len(cell)
    for _ in range(999):
        keys = [c + u * .999999 for c, u in zip(cell, rng.random(len(cell)))]
        for slot, value in zip(sorted(range(len(keys)), key=keys.__getitem__), values):
            y[slot] = value
        null.append(table.products(table.residuals(y)))
    return mine.score(table, null)


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def exact_cells(dl, opt):
    out = {}
    for group in mine.readings(dl, opt):
        for name, table in group:
            e = [0, 0, 0]
            r = table.residuals(table.y)
            var = sum(v * v for v in r) / len(r)
            e = [(o - m) / var for o, m in zip(table.products(r), table.exact_null())]
            out[name] = (len(table.x), len(table.pairs[1][0]), e[0], mine.d_of(e))
    return out


def main():
    dl, run, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    mine.below_normal()
    out.mkdir(parents=True, exist_ok=True)
    pub = published()
    cells = {r["reading"]: r for r in csv.DictReader(open(run / "cells.csv"))}
    checks = judge(cells, pub)

    opt = dict(mine.DEFAULTS)
    tables = dict(pair for group in mine.readings(dl, opt) for pair in group)
    zl = tables["zl_certain"]
    words = len(zl.all_pos)
    for quantity, want, got in (("doubtful separators", 1634, zl.separators[","]),
                                ("B words", 23188, words)):
        checks.append({"reading": "zl", "quantity": quantity, "published": want, "recount": got,
                       "unrounded": "", "result": "pass" if want == got else "fail",
                       "where": "issue #420 comment 3"})

    replay = []
    for name, (_, _, _, label) in CELLS.items():
        got = reviewed_draws(tables[name], label)
        for key in ("E1", "D"):
            full = pub[name]["full"][key]
            replay.append({"reading": name, "quantity": key, "reviewed": f"{full:.12f}",
                           "recount": f"{got[key]:.12f}",
                           "result": "pass" if abs(full - got[key]) < 1e-9 else "fail"})
    write(out / "replay.csv", replay)

    base = exact_cells(dl, opt)
    unstated = []
    for step, key, other in TOGGLES:
        alt = exact_cells(dl, {**opt, key: other})
        for name in CELLS:
            (n0, p0, e0, d0), (n1, p1, e1, d1) = base[name], alt[name]
            unstated.append({"step": step, "taken": opt[key], "other": other, "reading": name,
                             "eligible_change": n1 - n0, "pairs1_change": p1 - p0,
                             "E1_change": f"{e1 - e0:+.6f}", "D_change": f"{d1 - d0:+.6f}"})
    write(out / "unstated.csv", unstated)

    seeds = list(csv.DictReader(open(run / "seeds.csv")))
    for name, row in cells.items():
        seeds.append({"seed": str(mine.SEED), "reading": name, "E1": row["E1"], "D": row["D"]})
    spread, by_seed = [], {}
    for name in CELLS:
        for key in ("E1", "D"):
            values = [float(s[key]) for s in seeds if s["reading"] == name]
            hits = [shown(v, key) == pub[name][key] for v in values]
            for s, hit in zip((s for s in seeds if s["reading"] == name), hits):
                by_seed[s["seed"]] = by_seed.get(s["seed"], True) and hit
            spread.append({"reading": name, "quantity": key, "published": pub[name][key],
                           "reviewed_unrounded": f"{pub[name]['full'][key]:.6f}",
                           "exact_null": cells[name][f"exact_{key}"],
                           "seed_min": f"{min(values):.6f}", "seed_max": f"{max(values):.6f}",
                           "seeds_matching": sum(hits), "seeds": len(values)})
    spread.append({**{k: "" for k in spread[0]}, "reading": "all", "quantity": "E1 and D",
                   "seeds_matching": sum(by_seed.values()), "seeds": len(by_seed)})
    write(out / "spread.csv", spread)

    # Negative control: keeping the doubtful pairs must break the pair count.
    wrong = dict(cells, zl_certain=dict(cells["zl_certain"], pairs1=str(len(tables["zl_all"].pairs[1][0]))))
    caught = [r for r in judge(wrong, pub) if r["reading"] == "zl_certain" and r["quantity"] == "pairs1"]
    checks.append({"reading": "control", "quantity": "doubtful pairs kept is caught", "published": "fail",
                   "recount": caught[0]["result"], "unrounded": "",
                   "result": "pass" if caught[0]["result"] == "fail" else "fail",
                   "where": "scripts/t1062_compare.py"})
    write(out / "checks.csv", checks)

    failed = [r for r in checks if r["result"] == "fail"]
    for r in failed:
        print(f"fail {r['where']} {r['reading']} {r['quantity']}: {r['published']} published, "
              f"{r['recount']} recounted")
    print(f"{len(failed)} failed; replay {sum(r['result'] == 'pass' for r in replay)}/{len(replay)}")


if __name__ == "__main__":
    main()
