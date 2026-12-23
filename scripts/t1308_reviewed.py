"""Recount under the reviewed parse and plant, then compare. Usage: t1308_reviewed.py OUTDIR"""
import csv
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1308_recount as R  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEG = [(lg, sfx, seed) for lg in "AB" for sfx, seed in (("", 7), ("_s8", 8), ("_s9", 9))]


def parse():
    """A and B paragraphs as lists of (page, lang, opening)."""
    lang, paras, cur = {}, {"A": [], "B": []}, {}
    with open(R.ZL, encoding="utf-8") as fh:
        for raw in fh:
            h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
            if h:
                lang[h[1]] = h[2]
                continue
            m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
            if not m or m[1] not in lang:
                continue
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
            start = "<%>" in t or m[3] == "@"
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
            words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
            if not words:
                continue
            lg = lang[m[1]]
            if start or lg not in cur or cur[lg][0][0] != m[1]:
                cur[lg] = []
                paras[lg].append(cur[lg])
            cur[lg].append((m[1], lg, tuple(R.GLYPH.findall(words[0]))))
    return paras["A"] + paras["B"]


def plant(text, share, rng):
    """Line order; donors are non-first lines of the same page and first glyph."""
    ops = list(text.ops)
    donors = {}
    for i, (p, o, f) in enumerate(zip(text.page, ops, text.first)):
        donors.setdefault((p, f, o[0]), []).append(i)
    swaps = eligible = 0
    for a, b in text.pairs:
        x, y = ops[a], ops[b]
        if x[0] == y[0] and R.dist(x, y) <= 2:
            eligible += 1
            if rng.random() < share:
                cands = [j for j in donors.get((text.page[b], False, y[0]), [])
                         if j != b and R.dist(x, ops[j]) >= 3]
                if cands:
                    j = rng.choice(cands)
                    ops[b], ops[j] = ops[j], ops[b]
                    swaps += 1
    return ops, eligible, swaps


def measure(text, seed):
    rng = random.Random(seed)
    out = R.run_w(text, text.ops, rng)
    for g, v in R.run_g(text, text.ops, rng).items():
        out[g].update(v)
    return out


def negative(lg, sfx):
    with open(os.path.join(ROOT, "results", "nulls", f"t331_{lg}{sfx}.json")) as fh:
        base = json.load(fh)["base"]
    return R.Text([[(p["page"], lg, tuple(line[0])) for line in p["lines"] if line] for p in base])


def compute():
    R.plant = plant
    text = R.Text(parse())
    out = measure(text, R.SEED)
    out["plant50"] = R.run_plant(text, 0.5)
    out["plant100"] = R.run_plant(text, 1.0)
    for i, (lg, sfx, seed) in enumerate(NEG):
        t = negative(lg, sfx)
        out[f"neg_{lg}{seed}"] = measure(t, R.SEED + 1 + i)["AB"]
    return out


def line_of(path, needle):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if needle in line:
                return f"{path}:{n}"
    raise ValueError(needle)


def rows_of(out):
    rows = []

    def exact(name, claimed, mine, places, deciding, src):
        ok = round(mine, places) == claimed
        rows.append([name, claimed, f"{mine:.{places + 1}f}" if places else mine,
                     0, deciding, ok, src])

    def drawn(name, claimed, mine, tol, deciding, src):
        rows.append([name, claimed, f"{mine:.4f}", f"{tol:.4f}", deciding,
                     abs(claimed - mine) <= tol, src])

    def stat(prefix, v, key, claimed_oe, claimed_z, deciding_oe, deciding_z, src):
        s = v[key]
        drawn(f"{prefix} {key} O/E", claimed_oe, s["OE"], 3 * s["se_OE"] + 0.005, deciding_oe, src)
        drawn(f"{prefix} {key} z", claimed_z, s["z"], 3 * s["se_z"] + 0.05, deciding_z, src)

    def pstat(prefix, v, key, claimed_oe, claimed_z, deciding_z, src):
        for k, claimed, pad in (("OE", claimed_oe, 0.005), ("z", claimed_z, 0.05)):
            m = v[f"{key}_{k}"]
            se = v[f"{key}_se_{k}"]["mean"]
            drawn(f"{prefix} {key} {'O/E' if k == 'OE' else k}", claimed, m["mean"],
                  3 * (se ** 2 + m["sd"] ** 2) ** 0.5 + pad, deciding_z and k == "z", src)

    def pcount(name, claimed, m, src, places=0):
        pad = 0.5 if places == 0 else 0.0005
        drawn(name, claimed, m["mean"], 3 * m["sd"] + pad, False, src)

    with open(os.path.join(ROOT, "results", "t330.md"), encoding="utf-8") as fh:
        table = [(n, [c.strip() for c in line.strip().strip("|").split("|")])
                 for n, line in enumerate(fh, 1) if line.startswith("| ")]
    for n, cells in table[1:]:
        label, pairs, same = cells[0], int(cells[1]), int(cells[2])
        src = f"results/t330.md:{n}"
        D, Doe, Dz = (float(x) for x in cells[3].split("/"))
        wgs = [[float(x) for x in c.split("/")] for c in cells[4:7]]
        if label.startswith("Plant"):
            pct = 50 if "50%" in label else 100
            v, name = out[f"plant{pct}"], f"plant{pct}"
            swaps = int(re.search(r"\((\d+) swaps", label)[1])
            pcount(f"{name} swaps", swaps, v["swaps"], src)
            pcount(f"{name} pairs", pairs, v["pairs"], src)
            pcount(f"{name} same", same, v["same"], src)
            pcount(f"{name} D mean", D, v["D_obs"], src, 3)
            pstat(name, v, "D", Doe, Dz, pct == 100, src)
            for key, (c, oe, z) in zip("WGS", wgs):
                pcount(f"{name} {key} count", int(c), v[f"{key}_obs"], src)
                pstat(name, v, key, oe, z, False, src)
            continue
        if label.startswith("Voynich"):
            g = label.split()[1].replace("+", "")
            v, name, ab, voy = out[g], g, g == "AB", True
        else:
            m = re.search(r"T331 (\w) seed (\d)", label)
            name = f"neg_{m[1]}{m[2]}"
            v, ab, voy = out[name], False, False
        exact(f"{name} pairs", pairs, v["pairs"], 0, ab, src)
        exact(f"{name} same", same, v["same"], 0, ab, src)
        exact(f"{name} D mean", D, v["D"]["obs"], 3, ab, src)
        stat(name, v, "D", Doe, Dz, ab, voy, src)
        for key, (c, oe, z) in zip("WGS", wgs):
            exact(f"{name} {key} count", int(c), v[key]["obs"], 0, ab and key == "W", src)
            stat(name, v, key, oe, z, (ab and key in "WG") or (voy and key == "G"),
                 ab and key in "WG", src)

    f339 = line_of("findings.csv", "F339,")
    exact("F339 pairs", 3311, out["AB"]["pairs"], 0, True, f339)
    exact("F339 same", 246, out["AB"]["same"], 0, True, f339)
    exact("F339 D mean", 3.154, out["AB"]["D"]["obs"], 3, True, f339)
    exact("F339 W count", 15, out["AB"]["W"]["obs"], 0, True, f339)
    for name, g, key, k, claimed, deciding in (
            ("AB D O/E", "AB", "D", "OE", 0.940, True), ("AB D z", "AB", "D", "z", -2.3, True),
            ("A D z", "A", "D", "z", -0.8, True), ("B D z", "B", "D", "z", -2.3, True),
            ("AB W O/E", "AB", "W", "OE", 1.27, True), ("AB W z", "AB", "W", "z", 1.1, True),
            ("AB G O/E", "AB", "G", "OE", 0.53, True), ("AB G z", "AB", "G", "z", -11.5, True),
            ("A G O/E", "A", "G", "OE", 0.37, True), ("B G O/E", "B", "G", "OE", 0.63, True),
            ("B S O/E", "B", "S", "OE", 1.26, False), ("B S z", "B", "S", "z", 2.2, False)):
        s = out[g][key]
        tol = 3 * s[f"se_{k}"] + (0.005 if k == "OE" else 0.05)
        drawn(f"F339 {name}", claimed, s[k], tol, deciding, f339)
    for pct, claimed in ((100, 6.3), (50, 1.5)):
        v = out[f"plant{pct}"]
        tol = 3 * (v["D_se_z"]["mean"] ** 2 + v["D_z"]["sd"] ** 2) ** 0.5 + 0.05
        drawn(f"F339 plant{pct} D z", claimed, v["D_z"]["mean"], tol, pct == 100, f339)
    flagged = sum(abs(out[f"neg_{lg}{s}"]["D"]["z"]) >= 3 for lg, _, s in NEG)
    exact("F339 negatives flagged", 0, flagged, 0, False, f339)
    e = out["AB"]["W"]["E"]
    se = e / out["AB"]["W"]["obs"] * out["AB"]["W"]["se_OE"] * out["AB"]["W"]["E"]
    drawn("T330 row expected identical openings", 11.5, e, 3 * se + 0.05, False,
          line_of("tasks.csv", "T330,"))
    return rows


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    out = compute()
    with open(os.path.join(outdir, "reviewed.json"), "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")
    rows = rows_of(out)
    with open(os.path.join(outdir, "checks.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "T330", "recount", "tolerance", "deciding", "pass", "source"])
        w.writerows(rows)
    print("rows", len(rows), "deciding", sum(r[4] for r in rows),
          "deciding failed", sum(r[4] and not r[5] for r in rows),
          "other failed", sum(not r[4] and not r[5] for r in rows))
    for r in rows:
        if not r[5]:
            print(*r, sep=" | ")


if __name__ == "__main__":
    main()
