import csv
import importlib.util
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("blind", os.path.join(HERE, "t1309_recount.py"))
blind = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blind)

N = blind.NPERM
LINE = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(L\w?)>\s*(.*)")


def stripped(text):
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    return re.sub(r"\{([^}]*)\}", r"\1", text).strip()


def reviewed(t):
    return blind_bench.findall(re.sub(r"[^a-z]", "", t))


blind_bench = re.compile("|".join(blind.BENCHES) + r"|[a-z]")

VARIANTS = {
    "reviewed": reviewed,
    "keep_unreadable": lambda t: re.findall(r"@\d+;|" + "|".join(blind.BENCHES) + r"|[a-z?]",
                                            re.sub(r"[^a-z?@0-9;]", "", t)),
    "separators_split_benches": lambda t: blind_bench.findall(t),
    "eva_letters": lambda t: list(re.sub(r"[^a-z]", "", t)),
}


def runs(path, kind):
    out, cur = [], None
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            m = LINE.match(raw)
            if not m or m[4] != kind:
                continue
            if m[3] == "@" or cur is None or cur["page"] != m[1]:
                cur = {"page": m[1], "raw": []}
                out.append(cur)
            if reviewed(stripped(m[5])):
                cur["raw"].append(stripped(m[5]))
    return [r for r in out if len(r["raw"]) >= 8]


def series(rs, count, glyph=reviewed, first=0, last=0):
    out = []
    for r in rs:
        labels = [glyph(t) for t in r["raw"]]
        labels = labels[first : len(labels) - last]
        out.append([len(g) if count == "glyphs" else g.count(count) for g in labels])
    return out


def permute(data, seed, nperm=N):
    res = blind.test(data, seed, nperm)
    return res


def control(rs):
    base = series(rs, "i")
    for seed in range(10):
        rng = random.Random(3000 + seed)
        planted = [[v + (k // 4 if rng.random() < 0.5 else 0) for k, v in enumerate(ring)] for ring in base]
        yield seed, blind.test(planted, 4000 + seed, 2000)


rows = []


def add(name, theirs, mine, tol, deciding, ok):
    rows.append([name, theirs, mine, tol, "yes" if deciding else "no",
                 "na" if ok is None else "yes" if ok else "no"])


def exact(name, theirs, mine, deciding=True):
    add(name, theirs, mine, "exact", deciding, theirs == mine)


def close(name, theirs, mine, places, deciding=True):
    tol = 0.5 * 10 ** -places
    add(name, f"{theirs:.{places}f}", f"{mine:.{places + 2}f}", f"{tol:g}", deciding,
        abs(theirs - mine) <= tol + 1e-12)


def pvalue(name, theirs, mine, places=4, deciding=True):
    tol = 3 * (mine * (1 - mine) / N) ** 0.5 + (0.005 if places == 2 else 0)
    add(name, f"{theirs:.{places}f}", f"{mine:.4f}", f"{tol:.5f}", deciding, abs(theirs - mine) <= tol)


def main(outdir):
    paths = {name: os.path.join(blind.DATA, f) for name, f in blind.EDITIONS}
    data = {name: runs(p, "Lz") for name, p in paths.items()}

    sizes = "19 10 10 10 10 10 15 9 12 11 18 12 18 12 20 10 16 10 16 10"
    for ed, rs in data.items():
        exact(f"{ed} rings", 20, len(rs))
        exact(f"{ed} labels", 258, sum(len(r["raw"]) for r in rs))
        exact(f"{ed} labels per ring", sizes, " ".join(str(len(r["raw"])) for r in rs))

    theirs = {
        ("ZL", "i"): (0.134, 0.054, 0.9915), ("ZL", "e"): (0.157, 0.021, 0.9562),
        ("ZL", "glyphs"): (0.350, 0.217, 0.0055), ("IT2a", "i"): (0.133, 0.055, 0.9909),
        ("IT2a", "e"): (0.165, 0.039, 0.9286), ("IT2a", "glyphs"): (0.330, 0.205, 0.0151),
    }
    main_res = {}
    for k, ((ed, count), (mean, signed, p)) in enumerate(theirs.items()):
        res = main_res[ed, count] = permute(series(data[ed], count), 10 + k % 3)
        close(f"{ed} {count} mean abs rho", mean, res["mean_abs"], 3)
        close(f"{ed} {count} signed mean rho", signed, res["signed"], 3)
        pvalue(f"{ed} {count} p", p, res["p"])

    ctl = [(0.400, 0.0005), (0.450, 0.0005), (0.397, 0.0005), (0.437, 0.0005), (0.435, 0.0005),
           (0.438, 0.0005), (0.426, 0.0005), (0.368, 0.0020), (0.377, 0.0025), (0.399, 0.0010)]
    flagged = flagged_both = 0
    for seed, res in control(data["ZL"]):
        flagged += res["p"] < 0.05 / 3
        flagged_both += res["p"] < 0.05 / 3 and res["mean_abs"] >= 0.3
        add(f"control seed {seed} mean abs rho", f"{ctl[seed][0]:.3f}", f"{res['mean_abs']:.3f}",
            "random planting", False, None)
        add(f"control seed {seed} p", f"{ctl[seed][1]:.4f}", f"{res['p']:.4f}", "random planting", False, None)
    exact("control seeds flagged of 10", 10, flagged)
    exact("control passed", True, flagged >= 9)

    supported = [c for c in ("i", "e", "glyphs")
                 if all(main_res[ed, c]["p"] < 0.05 / 3 and main_res[ed, c]["mean_abs"] >= 0.3 for ed in data)]
    refuted = all(r["p"] > 0.2 for r in main_res.values())
    exact("verdict", "supported: glyphs",
          "supported: " + ", ".join(supported) if supported else "refuted" if refuted else "undecided")

    zl, it = main_res["ZL", "glyphs"], main_res["IT2a", "glyphs"]
    close("F488 ZL mean abs rho", 0.35, zl["mean_abs"], 2)
    close("F488 IT2a mean abs rho", 0.33, it["mean_abs"], 2)
    close("F488 ZL signed mean", 0.22, zl["signed"], 2)
    close("F488 IT2a signed mean", 0.21, it["signed"], 2)
    exact("F488 rings rising (ZL)", 15, zl["rising"])
    exact("F488 rings (ZL)", 20, len(data["ZL"]))
    pvalue("F488 ZL glyph p", 0.0055, zl["p"])
    pvalue("F488 IT2a glyph p", 0.0151, it["p"])
    add("F488 glyph p bar", "0.0167", f"{0.05 / 3:.4f}", "0.00005", True, abs(0.0167 - 0.05 / 3) <= 0.00005)
    pvalue("F488 ZL i p", 0.99, main_res["ZL", "i"]["p"], 2)
    pvalue("F488 IT2a i p", 0.99, main_res["IT2a", "i"]["p"], 2)
    pvalue("F488 e p low end (IT2a)", 0.93, main_res["IT2a", "e"]["p"], 2)
    pvalue("F488 e p high end (ZL)", 0.96, main_res["ZL", "e"]["p"], 2)
    close("F488 lowest per-ring rho (ZL)", -0.49, min(zl["rhos"]), 2)
    close("F488 highest per-ring rho (ZL)", 0.69, max(zl["rhos"]), 2)

    per_ring = [0.18, 0.69, -0.26, -0.10, 0.66, 0.35, -0.19, 0.57, 0.35, 0.28,
                0.43, 0.46, 0.01, 0.56, 0.18, 0.16, -0.29, -0.49, 0.63, 0.16]
    for k, value in enumerate(per_ring):
        close(f"T432b ring {k + 1} rho", value, zl["rhos"][k], 2)
    close("T432b locus order mean abs rho", 0.350, zl["mean_abs"], 3)
    close("T432b locus order signed", 0.217, zl["signed"], 3)
    exact("T432b locus order rings rising", 15, zl["rising"])
    pvalue("T432b locus order p", 0.0056, zl["p"], deciding=False)

    cuts = (("first label dropped", 1, 0, 0.401, 0.299, 0.0006),
            ("first and last dropped", 1, 1, 0.416, 0.256, 0.0012))
    for name, first, last, mean, signed, p in cuts:
        res = permute(series(data["ZL"], "glyphs", first=first, last=last), 20 + last)
        close(f"T432b {name} mean abs rho", mean, res["mean_abs"], 3, False)
        close(f"T432b {name} signed", signed, res["signed"], 3, False)
        pvalue(f"T432b {name} p", p, res["p"], deciding=False)

    kinds = {"Lf": (0, 0), "L0": (8, 130, 0.184, 0.008, 2, 0.3425), "Ls": (1, 12, 0.293, -0.293, 0, 0.3619),
             "Ln": (2, 18, 0.493, -0.493, 0, 0.0930), "Lt": (0, 0), "Lc": (0, 0)}
    for k, (kind, v) in enumerate(kinds.items()):
        rs = runs(paths["ZL"], kind)
        exact(f"T432b {kind} runs", v[0], len(rs), False)
        exact(f"T432b {kind} labels", v[1], sum(len(r["raw"]) for r in rs), False)
        if len(v) > 2:
            res = permute(series(rs, "glyphs"), 30 + k)
            close(f"T432b {kind} mean abs rho", v[2], res["mean_abs"], 3, False)
            close(f"T432b {kind} signed", v[3], res["signed"], 3, False)
            exact(f"T432b {kind} rising runs", v[4], res["rising"], False)
            pvalue(f"T432b {kind} p", v[5], res["p"], deciding=False)

    with open(os.path.join(outdir, "checks.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "T432", "recount", "tolerance", "deciding", "pass"])
        w.writerows(rows)

    print("control flagged", flagged, "with mean abs rho bar too", flagged_both)
    for name, glyph in VARIANTS.items():
        for k, ed in enumerate(data):
            raws = [t for r in data[ed] for t in r["raw"]]
            changed = sum(len(glyph(t)) != len(reviewed(t)) for t in raws)
            res = permute(series(data[ed], "glyphs", glyph), 12)
            print("variant", name, ed, "changed", changed, f"mean_abs {res['mean_abs']:.4f}",
                  f"signed {res['signed']:.4f}", f"rising {res['rising']}", f"p {res['p']:.4f}")
    dec = [r for r in rows if r[4] == "yes"]
    print("deciding", len(dec), "passed", sum(r[5] == "yes" for r in dec))
    other = [r for r in rows if r[4] == "no" and r[5] != "na"]
    print("other", len(other), "passed", sum(r[5] == "yes" for r in other),
          "not compared", sum(r[5] == "na" for r in rows))
    for r in rows:
        if r[5] == "no":
            print("FAIL", r)


if __name__ == "__main__":
    main(sys.argv[1])
