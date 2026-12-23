"""Compare the recount with the logged report and finding, and measure the unstated steps.
Usage: t1439_checks.py ZL_FILE NAIBBE_CSV BIBLE_DIR REPORT_MD OUT_DIR"""
import csv, json, math, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1439_recount as R

NAMES = ("voynich", "one", "multi")
KEYS = [f"D{s}" for s in R.SEPS] + ["slope", "low", "high", "rss_log", "rss_one", "c_one", "c1", "c2"]

def report(path):
    out, lines = {}, Path(path).read_text(encoding="utf-8").splitlines()
    rows = [(n, l) for n, l in enumerate(lines, 1) if re.match(r"\| (Voynich|ONE|MULTI)", l)]
    for name, (n, line) in zip(NAMES, rows):
        c = [x.strip() for x in line.strip("|").split("|")]
        cells = c[1:11] + [c[11]] + c[12].split(" / ") + c[13].split(" / ") + [c[14]] + c[15].split(", ")
        out[name] = (dict(zip(KEYS, cells)), c[16], n)
    return out

def compare(name, target, run, se, where):
    d = len(target.partition(".")[2])
    tol = 4 * math.sqrt(2) * se + .5 * 10 ** -d
    got = f"{run:.{d}f}"
    same = got == f"{float(target):.{d}f}"
    return {"name": name, "source": where, "logged": target, "recount": got, "se": f"{se:.6g}",
            "tolerance": f"{tol:.6g}", "deciding": "yes",
            "pass": "yes" if same or abs(float(target) - run) <= tol else "no",
            "same_digits": "yes" if same else "no"}

def exact(name, target, got, where):
    same = "yes" if got[0] == target else "no"
    return {"name": name, "source": where, "logged": target, "recount": got[0], "se": "", "tolerance": "exact",
            "deciding": "yes", "pass": same, "same_digits": same, "fresh_seed": got[1],
            "fresh_pass": "yes" if got[1] == target else "no", "braces_deleted": got[2],
            "braces_deleted_pass": "yes" if got[2] == target else "no"}

def checks(res, rep):
    k = res["braces_kept"]["texts"]
    d = res["braces_deleted"]["texts"]
    rows = []

    def add(label, text, key, target, where):
        t = k[text]
        row = compare(label, target, t["seed4"][key], t["se"][key], where)
        fresh = compare(label, target, t["fresh"][key], t["se"][key], where)
        old = compare(label, target, d[text]["seed4"][key], d[text]["se"][key], where)
        row.update(fresh_seed=fresh["recount"], fresh_pass=fresh["pass"],
                   braces_deleted=old["recount"], braces_deleted_pass=old["pass"])
        rows.append(row)

    def calls(f):
        return [f(k, "seed4"), f(k, "fresh"), f(d, "seed4")]

    for name in NAMES:
        cells, call, n = rep[name]
        where = f"results/t275.md:{n}"
        for key in KEYS:
            add(f"{name} {key}", name, key, cells[key], where)
        rows.append(exact(f"{name} scale-free", call,
                          calls(lambda t, run: "yes" if t[name][run]["scale_free"] else "no"), where))
    ledger = "findings.csv F277"
    for s, v in zip(R.SEPS, "1.11 1.23 1.29 1.39 1.46 1.55 1.60 1.58 1.74 1.72".split()):
        add(f"F277 voynich D{s}", "voynich", f"D{s}", v, ledger)
    for label, text, key, v in (
            ("ONE low end", "one", "D24", "1.03"), ("ONE high end", "one", "Dmax", "1.20"),
            ("ONE C", "one", "c_one", "63"), ("MULTI low end", "multi", "D24", "1.04"),
            ("MULTI high end", "multi", "Dmax", "1.22"), ("slope", "voynich", "slope", "0.23"),
            ("slope below 384", "voynich", "low", "0.29"), ("slope above 384", "voynich", "high", "0.17"),
            ("RSS one-scale", "voynich", "rss_one", "0.028"), ("RSS log", "voynich", "rss_log", "0.015")):
        add(f"F277 {label}", text, key, v, ledger)
    for label, key, target in (("two-scale C1 (about)", "c1", "126"), ("two-scale C2 (about)", "c2", "3200")):
        def rounded(t, run, key=key):
            x = t["voynich"][run][key]
            return str(int(float(f"{x:.2g}"))) if key == "c2" else f"{x:.0f}"
        rows.append(exact(f"F277 {label}", target, calls(rounded), ledger))
    rows.append(exact("control outcome", "FAIL", calls(
        lambda t, run: "PASS" if not t["one"][run]["scale_free"] and t["multi"][run]["scale_free"] else "FAIL"),
        "results/t275.md:9"))
    return rows

def disjoint_curve(win, seed=4):
    rnd, out = random.Random(seed), []
    nb = win.n // R.B
    for s in R.SEPS:
        lag, obs, null = s // R.B, 0.0, 0.0
        for _ in range(R.PAIRS):
            i = rnd.randrange(nb - lag) * R.B
            j = i + s
            cross = math.sumprod(win.mean[i], win.mean[j])
            obs += win.norm[i] + win.norm[j] - 2 * cross
            var = (win.msq[i] + win.msq[j]) / 2 - (win.norm[i] + win.norm[j] + 2 * cross) / 4
            null += 4 * var / (2 * R.B - 1)
        out.append(obs / null)
    return out

def median_curve(st, seed=4):
    acc, sq = [], []
    for f in R.features(st):
        a, b = [0.0], [0.0]
        for w in st:
            x = f(w)
            a.append(a[-1] + x)
            b.append(b[-1] + x * x)
        acc.append(a)
        sq.append(b)
    rnd, out = random.Random(seed), []
    for s in R.SEPS:
        starts = [rnd.randrange(len(st) - s - R.B) for _ in range(R.PAIRS)]
        ratios = []
        for a, b in zip(acc, sq):
            obs = null = 0.0
            for i in starts:
                j = i + s
                x, y = a[i + R.B] - a[i], a[j + R.B] - a[j]
                m = (x + y) / (2 * R.B)
                var = (b[i + R.B] - b[i] + b[j + R.B] - b[j]) / (2 * R.B) - m * m
                obs += ((x - y) / R.B) ** 2
                null += 4 * var / (2 * R.B - 1)
            ratios.append(obs / null)
        out.append(statistics.median(ratios))
    return out

def variants(zl, table_csv, bibles):
    tab = R.tables(table_csv)
    _, texts = R.streams(zl, tab, bibles, True)
    out = {}

    def add(step, name, d):
        out.setdefault(step, {})[name] = R.values(d)

    for name, st in texts.items():
        win = R.Windows(st)
        add("disjoint 24-word blocks", name, disjoint_curve(win))
        add("median over features", name, median_curve(st))
    V = R.layout(zl, True)
    add("first lines kept", "voynich", R.Windows(R.flat(V)).curve(4))
    ros = R.layout(zl, True, r"f\d+[rv]\d?|fRos")
    add("rosette page kept", "voynich", R.Windows(R.stream(ros)).curve(4))
    skel = [[(sum(map(len, p)), sum(sum(map(len, l)) for l in body) / len(body))
             for p in pg for body in [p[:-1] if len(p) > 1 else p]] for pg in V]
    ratio, toks = R.junction(V), R.plaintext(bibles)
    scale = R.mean_len(R.flat(R.generate(tab, toks, skel, 1.0, ratio, 0, 0, 3, 1))) / R.mean_len(R.flat(V))
    one = R.generate(tab, toks, skel, scale, ratio, 1.5, 1, 1, 7, .3, 1.3, .05, (118,), .8)
    add("ONE with SD 0.8", "one", R.Windows(R.stream(one)).curve(4))
    return out

def main():
    zl, table_csv, bibles, md, out = sys.argv[1:6]
    res = json.loads(Path(out, "recount.json").read_text())
    rows = checks(res, report(md))
    with open(Path(out, "checks.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    Path(out, "variants.json").write_text(json.dumps(variants(zl, table_csv, bibles), indent=1) + "\n")
    for col in ("pass", "same_digits", "fresh_pass", "braces_deleted_pass"):
        bad = [r["name"] for r in rows if r[col] != "yes"]
        print(col, len(rows) - len(bad), "of", len(rows), "failing:", "; ".join(bad) or "none")

if __name__ == "__main__":
    main()
