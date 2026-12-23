"""T1368: judge the T185 recount against the logged values. Standard library only.

Usage: t1368_compare.py DL OUT
Writes OUT/checks.csv, OUT/unstated.csv, OUT/summary.txt. Needs t1368_recount.py beside it.
"""
import csv, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1368_recount as R

BASE = dict(R.DEFAULT, sel="minw:80", loci="P", az="1", tags="remove", order="num", weight="min", shifts="1",
            brace="keep")
TARGET = {"pages": 51, "quires": 9, "obs": 0.0136, "null_mean": -0.0002, "p": 0.025, "draws": 200}
HDRFILE = "dl/ivtff/ZL3b-n.txt"


def opts(**kw):
    o = dict(BASE)
    o.update({k: str(v) for k, v in kw.items()})
    return o


def hdrline(dl, pg_cache={}):
    if dl not in pg_cache:
        pg_cache[dl] = R.read_pages(os.path.join(dl, "ZL3b-n.txt"), opts())[0]
    return pg_cache[dl]


def rounded_ok(v, target, digits):
    half = 0.5 * 10 ** -digits
    return target - half <= v < target + half


def judge(r):
    nd = r["draws"]
    se_o = r["null_sd"] / math.sqrt(nd)
    se_t = se_o * math.sqrt(nd / TARGET["draws"])
    tol_m = 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.00005
    p_o, p_t = r["p_plus1"], TARGET["p"]
    floor = 1 / (nd + 1)
    if p_o in (0.0, 1.0) or abs(p_o - floor) < 1e-12:
        pb = (5 + r["hits"] + 1) / (TARGET["draws"] + nd + 2)
        se_p = math.sqrt(pb * (1 - pb) / nd) ; se_pt = math.sqrt(pb * (1 - pb) / TARGET["draws"])
    else:
        se_p = math.sqrt(p_o * (1 - p_o) / nd); se_pt = math.sqrt(p_t * (1 - p_t) / TARGET["draws"])
    tol_p = 4 * math.sqrt(se_p ** 2 + se_pt ** 2) + 0.0005
    rows = [
        ("pages", TARGET["pages"], r["pages"], 0, r["pages"] == TARGET["pages"]),
        ("quires", TARGET["quires"], r["quires"], 0, r["quires"] == TARGET["quires"]),
        ("obs_diff", TARGET["obs"], r["obs"], 0.00005, rounded_ok(r["obs"], TARGET["obs"], 4)),
        ("null_mean", TARGET["null_mean"], r["null_mean"], tol_m, abs(r["null_mean"] - TARGET["null_mean"]) <= tol_m),
        ("p", TARGET["p"], p_o, tol_p, abs(p_o - p_t) <= tol_p),
        ("call_undecided", "p>0.01", p_o, 0.01, p_o > 0.01),
    ]
    return rows


def fmt(x):
    return ("%.6f" % x) if isinstance(x, float) else str(x)


def main():
    R.lower_priority()
    dl, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    pgh = hdrline(dl)
    base = R.run(dl, opts())
    checks, summ = [], []

    def add(reading, r, note=""):
        for name, t, v, tol, ok in judge(r):
            diff = ""
            checks.append([reading, name, fmt(t), fmt(v), fmt(tol), "pass" if ok else "FAIL", note if not ok else "", diff])

    def cases(r, ref):
        a, b = set(r["page_list"]), set(ref["page_list"])
        return " ".join("%s:%d" % (HDRFILE, pgh[p]["line"]) for p in sorted(a ^ b, key=lambda p: pgh[p]["line"]))

    summ.append("reading judged: committed loader (braces keep letters), draws=20000 seed t1368:null shifts 1..n-1")
    add("judged", base)
    # draw-stream replay beside the judged reading
    rep = R.run(dl, opts(draws=200, seed=8))
    summ.append("replay 200 draws seed 8: null_mean %.6f p %.6f hits %d" % (rep["null_mean"], rep["p_plus1"], rep["hits"]))
    add("replay_200_seed8", rep)
    # same reading with the shift set 0..n-1
    s0 = R.run(dl, opts(shifts=0))
    add("shifts_0_to_n-1", s0)
    # logged-era brace reading
    dl_ = R.run(dl, opts(brace="delete", draws=200, seed=8))
    add("brace_delete_logged_era", dl_, cases(dl_, base))
    # negative controls
    rnd = random.Random("t1368:neg")
    lab = base["labels"]
    o = opts()
    # shuffled quire labels, 200 draws, observed value must not be reproduced as its mean
    sh = []
    for _ in range(200):
        l2 = list(lab); rnd.shuffle(l2)
        sh.append(R.stat_from(base, l2, o))
    m = sum(sh) / 200
    sd = math.sqrt(sum((x - m) ** 2 for x in sh) / 199)
    z = (base["obs"] - m) / (sd / math.sqrt(200))
    hit = sum(x >= base["obs"] - 1e-12 for x in sh)
    summ.append("negative control (labels shuffled across pages, 200): mean %.6f sd %.6f hits>=obs %d" % (m, sd, hit))
    ctrl_ok = abs(m - base["obs"]) > 3 * sd / math.sqrt(200)
    checks.append(["negative_control", "shuffled_labels_mean_differs_from_obs", fmt(base["obs"]), fmt(m), fmt(3 * sd / math.sqrt(200)),
                   "pass" if ctrl_ok else "FAIL", "", ""])
    # toggles (unstated steps)
    tog = [
        ("page selection", "all 95 herbal A pages", dict(sel="all")),
        ("page selection", "words >= 79", dict(sel="minw:79")),
        ("page selection", "words >= 81", dict(sel="minw:81")),
        ("page selection", "words >= 100", dict(sel="minw:100")),
        ("loci", "all locus types, not P only", dict(loci="any")),
        ("word filter", "no a-z filter", dict(az="0")),
        ("tags", "a removed tag splits words", dict(tags="space")),
        ("page order", "file order, not folio number then name", dict(order="file")),
        ("weights", "equal weight per distance", dict(weight="dist")),
        ("weights", "pair-weighted pooled means", dict(weight="pair")),
        ("braces", "letters in {...} deleted", dict(brace="delete")),
        ("braces", "{...} dropped as a gap", dict(brace="drop")),
        ("JS log", "natural log", dict(log="e")),
        ("shift set", "0..n-1 (identity allowed)", dict(shifts=0)),
    ]
    unst = []
    for step, alt, kw in tog:
        r = R.run(dl, dict(opts(**kw), draws="200", seed="8"))
        ok_obs = rounded_ok(r["obs"], TARGET["obs"], 4)
        unst.append([step, alt, r["pages"], fmt(r["obs"]), fmt(r["null_mean"]), fmt(r["p_plus1"]), "yes" if ok_obs else "no",
                     cases(r, base) if not ok_obs and "sel" in kw else ""])
        if not ok_obs:
            checks.append(["toggle:" + step + ":" + alt, "obs_diff", fmt(TARGET["obs"]), fmt(r["obs"]), "0.00005", "FAIL",
                           cases(r, base), ""])
    with open(os.path.join(out, "checks.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reading", "check", "target", "own", "tolerance", "verdict", "diff_cases", "extra"])
        w.writerows(checks)
    with open(os.path.join(out, "unstated.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "alternative", "pages", "obs_diff", "null_mean_200_seed8", "p_200_seed8", "obs_matches_0.0136", "diff_cases"])
        w.writerows(unst)
    summ.append("judged: pages %d quires %d obs %.6f null_mean %.6f (sd %.6f) hits %d/%d p %.5f; exact null mean %.6f exact p %.4f over %d shifts" % (
        base["pages"], base["quires"], base["obs"], base["null_mean"], base["null_sd"], base["hits"], base["draws"], base["p_plus1"],
        base["exact_mean"], base["exact_p"], base["exact_shifts"]))
    # pages near the threshold
    cnt = near_threshold(dl, pgh)
    summ.append("pages at 75-85 words: " + cnt)
    with open(os.path.join(out, "summary.txt"), "w", newline="\n") as f:
        f.write("\n".join(summ) + "\n")
    print("\n".join(summ))


def near_threshold(dl, pgh):
    o = opts()
    out = []
    for p, d in pgh.items():
        if d["hdr"].get("I") == "H" and d["hdr"].get("L") == "A":
            n = sum(len(R.words(t, o)) for _, t in d["lines"])
            if 75 <= n <= 85:
                out.append("%s=%d(%s:%d)" % (p, n, HDRFILE, d["line"]))
    return " ".join(out)


if __name__ == "__main__":
    main()
