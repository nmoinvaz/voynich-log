"""T1400: check the recount against T190 and T195. Usage: t1400_compare.py RECOUNT_JSON OUT_CSV"""
import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET_DRAWS = 500  # results/t184_192.md and t193_200.md: the reviewed functions draw 500


def find(path, pattern, after=None):
    """First line matching pattern (below the `after` heading), as (match, "path:line")."""
    armed = after is None
    for n, line in enumerate((ROOT / path).read_text(encoding="utf-8").splitlines(), 1):
        if not armed:
            armed = line.startswith(after)
            continue
        m = re.search(pattern, line)
        if m:
            return m, f"{path}:{n}"
    raise SystemExit(f"no target {pattern} in {path}")


def targets():
    a, at_a = find("results/t184_192.md", r"^\| (\d+) \| ([\d.]+)% \| ([\d.]+)% \| ([\d.]+) \|",
                   "## T190")
    b, at_b = find("results/t193_200.md", r"^\| ([\d.]+)% \| ([\d.]+)% \| ([\d.]+) \|", "## T195")
    for row, tail, vals in (("F192", "6.6% of first-line words vs 4.8%", a.groups()[1:3]),
                            ("F197", "5.1% vs 4.3%", b.groups()[0:2])):
        m, _ = find("findings.csv", rf"^{row},.*?([\d.]+)%[^,%]*?vs ([\d.]+)%")
        assert m.groups() == tuple(vals), (row, tail, m.groups())
    return dict(paragraphs=(int(a[1]), at_a), share190=(float(a[2]), at_a),
                null190=(float(a[3]), at_a), p190=(float(a[4]), at_a),
                share195=(float(b[1]), at_b), null195=(float(b[2]), at_b),
                p195=(float(b[3]), at_b))


def p_check(own, target):
    n_t, n_o = TARGET_DRAWS, own["draws"]
    hits_t = round(target * (n_t + 1)) - 1
    if hits_t in (0, n_t) or own["hits"] in (0, n_o):
        bar = (hits_t + own["hits"] + 1) / (n_t + n_o + 2)
        se_t, se_o = (math.sqrt(bar * (1 - bar) / n) for n in (n_t, n_o))
    else:
        se_t, se_o = (math.sqrt(p * (1 - p) / n) for p, n in ((target, n_t), (own["p"], n_o)))
    tol = 4 * math.hypot(se_t, se_o) + .0005
    return abs(own["p"] - target) <= tol, f"{own['p']:.4f}", f"{tol:.4f}"


def mean_check(own, target):
    se_o = own["null_sd"] / math.sqrt(own["draws"])
    se_t = se_o * math.sqrt(own["draws"] / TARGET_DRAWS)
    tol = 400 * math.hypot(se_t, se_o) + .05
    return abs(100 * own["null_mean"] - target) <= tol, f"{100 * own['null_mean']:.4f}%", f"{tol:.4f}"


def share_check(own, target):
    shown = f"{own['share_first']:.1%}"
    exact = f"{own['odd_first']}/{own['words_first']}={100 * own['share_first']:.4f}%"
    return shown == f"{target}%", exact, "last digit"


def rows(res, tg):
    r, s = res["t190"], res["t195"]
    yield ("D1", "paragraphs", "paragraphs", res["paragraphs"] == tg["paragraphs"][0],
           str(res["paragraphs"]), "exact")
    yield ("D2", "T190 first-line share", "share190", *share_check(r, tg["share190"][0]))
    yield ("D3", "T190 random line", "null190", *mean_check(r, tg["null190"][0]))
    yield ("D4", "T190 p", "p190", *p_check(r, tg["p190"][0]))
    yield ("D5", "T190 call p<0.01", "p190", r["p"] < .01, f"{r['p']:.4f}", "call")
    yield ("D6", "T195 first-line share", "share195", *share_check(s, tg["share195"][0]))
    yield ("D7", "T195 random line", "null195", *mean_check(s, tg["null195"][0]))
    yield ("D8", "T195 p", "p195", *p_check(s, tg["p195"][0]))
    yield ("D9", "T195 call p<0.01", "p195", s["p"] < .01, f"{s['p']:.4f}", "call")


def verdict(res, tg):
    return [row[0] for row in rows(res, tg) if not row[3]]


def main():
    recount = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    tg = targets()
    # negative control: each wrong target must fail its row
    for key, wrong, row in (("paragraphs", 710, "D1"), ("share190", 6.5, "D2"),
                            ("null190", 5.3, "D3"), ("p190", .05, "D4"), ("share195", 5.2, "D6"),
                            ("null195", 4.9, "D7"), ("p195", .08, "D8")):
        assert row in verdict(recount["judged"], {**tg, key: (wrong, tg[key][1])}), row
    with open(sys.argv[2], "w", encoding="utf-8", newline="") as fh:
        out = csv.writer(fh, lineterminator="\n")
        out.writerow("row reading quantity target target_at own tolerance deciding result".split())
        for name, res in recount.items():
            if name in ("inputs", "rebuild"):
                continue
            for row, quantity, key, ok, own, tol in rows(res, tg):
                out.writerow([row, name, quantity, tg[key][0], tg[key][1], own, tol,
                              "yes" if name == "judged" else "no", "pass" if ok else "FAIL"])
    bad = verdict(recount["judged"], tg)
    print("judged", "supported" if not bad else f"refuted {bad}")
    for name, res in recount.items():
        if name not in ("inputs", "rebuild"):
            print(name, verdict(res, tg) or "all pass")


if __name__ == "__main__":
    main()
