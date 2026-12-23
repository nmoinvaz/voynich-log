"""Compare T137's printed values with the recount. Usage: t1529_check.py REVIEWED_JSON OUT_CSV [LOADER_TO_JUDGE]"""
import csv, json, math, sys

# results/t135_137.md: real %, shuffled %, ratio, p
T137 = {("A", 1): ("4.9", "12.2", "0.40", "0.005"), ("A", 2): ("16.8", "16.9", "0.99", "0.433"),
        ("A", 3): ("15.1", "15.4", "0.98", "0.383"), ("A", 4): ("16.3", "15.2", "1.08", "0.910"),
        ("B", 1): ("8.1", "14.3", "0.56", "0.005"), ("B", 2): ("19.8", "17.4", "1.13", "1.000"),
        ("B", 3): ("18.5", "17.5", "1.06", "0.940"), ("B", 4): ("19.5", "17.7", "1.10", "1.000")}
N = 200


def tol_share(r):
    return 4 * math.sqrt(2) * 100 * r["se"] + 0.05


def tol_ratio(r):
    return 4 * math.sqrt(2) * r["ratio"] * r["se"] / r["shuffled"] + 0.005


def tol_p(target, r):
    pt, po = float(target), r["p"]
    ht = round(pt * (N + 1)) - 1
    edge = lambda p: p <= 0 or p >= 1 - 1e-9 or abs(p - 1 / (N + 1)) < 5e-4
    if edge(pt) or edge(po):
        pbar = (ht + r["hits"] + 1) / (2 * N + 2)
        a = b = pbar * (1 - pbar) / N
    else:
        a, b = pt * (1 - pt) / N, po * (1 - po) / N
    return 4 * math.sqrt(a + b) + 0.0005


def main():
    data = json.load(open(sys.argv[1]))
    judged = sys.argv[3] if len(sys.argv) > 3 else "logged_loader"
    own = {(r["lang"], r["pos"]): r for r in data[judged]}
    now = {(r["lang"], r["pos"]): r for r in data.get("committed_loader", data[judged])}
    out = []

    def add(name, target, value, tol, deciding, ok, committed=""):
        out.append([name, target, value, tol, committed, "yes" if deciding else "no",
                    "pass" if ok else "fail"])

    for key, (real, shuf, ratio, p) in T137.items():
        r, c, tag = own[key], now[key], f"{key[0]} pos{key[1]}"
        v = f"{100 * r['real']:.1f}"
        add(f"{tag} real %", real, v, "exact", True, v == real, f"{100 * c['real']:.1f}")
        for label, target, value, tol, comm in (
                ("shuffled %", shuf, 100 * r["shuffled"], tol_share(r), f"{100 * c['shuffled']:.2f}"),
                ("ratio", ratio, r["ratio"], tol_ratio(r), f"{c['ratio']:.3f}"),
                ("p", p, r["p"], tol_p(p, r), f"{c['p']:.3f}")):
            add(f"{tag} {label}", target, f"{value:.4f}", f"{tol:.4f}", True,
                abs(value - float(target)) <= tol, comm)
    for lang, target in (("A", "0.40"), ("B", "0.56")):
        r = own[lang, 1]
        add(f"F135 {lang} pos1 ratio", target, f"{r['ratio']:.4f}", f"{tol_ratio(r):.4f}", True,
            abs(r["ratio"] - float(target)) <= tol_ratio(r))
        add(f"F135 {lang} pos1 p", "0.005", f"{r['p']:.4f}", f"{tol_p('0.005', r):.4f}", True,
            abs(r["p"] - 0.005) <= tol_p("0.005", r))
    for lang, lo, hi in (("A", "0.98", "1.08"), ("B", "1.06", "1.13")):
        rows = [own[lang, k] for k in (2, 3, 4)]
        for label, target, r in (("low", lo, min(rows, key=lambda x: x["ratio"])),
                                 ("high", hi, max(rows, key=lambda x: x["ratio"]))):
            add(f"F135 {lang} pos2-4 {label} ratio", target, f"{r['ratio']:.4f}",
                f"{tol_ratio(r):.4f}", True, abs(r["ratio"] - float(target)) <= tol_ratio(r))
    for label, rows in (("", own), (" (committed loader)", now)):
        avoid = lambda r: r["ratio"] <= 0.8 and r["p"] < 0.01
        later = [f"{l}{k}" for (l, k), r in rows.items() if k > 1 and avoid(r)]
        start = [l for (l, k), r in rows.items() if k == 1 and avoid(r)]
        add(f"call: no position 2-4 avoids{label}", "none", " ".join(later) or "none", "", not label,
            not later)
        add(f"call: position 1 avoids{label}", "A or B", " ".join(start) or "none", "", not label,
            bool(start))
    for label, rows in (("recount", {k: r["ratio"] for k, r in own.items()}),
                        ("T137 printed", {k: float(v[2]) for k, v in T137.items()})):
        outside = [f"{l}{k}={v:.2f}" for (l, k), v in rows.items()
                   if k > 1 and not 0.9 <= round(v, 2) <= 1.1]
        add(f"row clause: positions 2-4 in 0.9-1.1 ({label})", "all", " ".join(outside) or "all",
            "", False, not outside)
    for key in T137:
        add(f"{key[0]} pos{key[1]} pairs", "not printed", own[key]["pairs"], "", False, True,
            now[key]["pairs"])
    with open(sys.argv[2], "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "t137", "recount", "tolerance", "committed_loader", "deciding", "pass"])
        w.writerows(out)
    dec = [r for r in out if r[5] == "yes"]
    print(f"deciding {len(dec)}, failing {sum(r[6] == 'fail' for r in dec)}; all rows {len(out)}, "
          f"failing {sum(r[6] == 'fail' for r in out)}")
    for r in out:
        if r[6] == "fail":
            print("FAIL", r)


main()
