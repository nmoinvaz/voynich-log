"""T1550: recount of T145 under the reviewed code's conventions, rebuilt from the data.

Usage: t1550_reviewed.py DL CACHE OUT
CACHE is the tracked results/mx_chants.json, read only to compare with the rows built from the CSV.
"""
import csv, json, random, re, sys
from pathlib import Path

PIECE = re.compile(r" [PSBG] |[9a-sA-S]+|-+")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
RANK = {"": 0, "B": 1, "S": 2, "P": 3, "G": 4}
# report value and printed decimals (None: exact count)
TARGET = {
    "cantus": {"units": (2853, None), "real": (20.7, 1), "shuffled": (20.3, 1), "ratio": (1.02, 2), "p": (.960, 3)},
    "A": {"units": (114, None), "real": (4.7, 1), "shuffled": (12.2, 1), "ratio": (.39, 2), "p": (.005, 3)},
    "B": {"units": (82, None), "real": (8.3, 1), "shuffled": (14.5, 1), "ratio": (.58, 2), "p": (.005, 3)},
}
BASE = {"sample": 20000, "sample_seed": 3, "min_lines": 4, "sorted": True, "gap_hides_break": True,
        "brackets_are_notes": False, "braces": "keep", "other_words": "drop", "foldouts": False,
        "seed": 7, "draws": 200}


def folio_key(f):
    m = re.match(r"(\d+)([rv]?)", f or "")
    return (int(m[1]), m[2]) if m else (10**9, "")


def chants(dl):
    csv.field_size_limit(10**8)
    rows = []
    with open(dl / "cantus/csv/chant.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["volpiano"]:
                try:
                    seq = float(r["sequence"])
                except ValueError:
                    seq = 1e9
                rows.append((r["source_id"], folio_key(r["folio"]), seq, r["id"], r["volpiano"]))
    return rows


def staff_firsts(v, c):
    """First note of each staff line."""
    if not c["gap_hides_break"]:
        v = v.replace("6", "")
    v = re.sub(r"^1", "", v).replace("77", " P ").replace("7", " S ")
    v = re.sub(r"[345]", " B ", v).replace("6", " G ")
    v = re.sub(r"[iIwxyzWXYZ0128]", "", v)
    if c["brackets_are_notes"]:
        v = v.replace(")", "g").replace("(", "a")
    out, pending, word = [], "", ""
    for tok in PIECE.findall(v) + ["---"]:
        if tok[0] == " " or tok.startswith("---"):
            if word:
                if not out or pending in ("S", "P"):
                    out.append(word[0].lower())
                pending, word = "", ""
            if tok[0] == " " and RANK[tok[1]] > RANK[pending]:
                pending = tok[1]
        elif tok[0] != "-":
            word += tok
    return out


def cantus(rows, c):
    if c["sorted"]:
        rows = sorted(rows, key=lambda r: r[:3])
    if c["sample"]:
        rows = random.Random(c["sample_seed"]).sample(rows, min(c["sample"], len(rows)))
    units = (staff_firsts(r[4], c) for r in rows)
    return [u for u in units if len(u) >= c["min_lines"]]


def voynich(dl, c):
    lang, pages = {}, {}
    name = r"f\w+" if c["foldouts"] else r"f\d+[rv]\d?"
    for raw in open(dl / "ivtff/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(rf"<({name})>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(rf"<({name})\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if c["braces"] == "keep" else "", t).replace(",", ".")
        words = [w.strip() for w in t.split(".") if w.strip()]
        if c["other_words"] == "drop":
            words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        if words:
            first = GLYPH.match(words[0])
            pages.setdefault(m[1], []).append(first[0] if first else words[0][0])
    return {L: [u for p, u in pages.items() if lang.get(p) == L and len(u) >= c["min_lines"]] for L in "AB"}


def same(ls):
    return sum(a == b for a, b in zip(ls, ls[1:]))


def measure(units, seed, draws):
    pairs = sum(len(u) - 1 for u in units)
    hits = sum(map(same, units))
    rnd = random.Random(seed)
    sh = [sum(same(rnd.sample(u, len(u))) for u in units) / pairs for _ in range(draws)]
    mean = sum(sh) / draws
    real = hits / pairs
    low = sum(s <= real for s in sh)
    return {"units": len(units), "pairs": pairs, "same": hits, "real": real, "shuffled": mean,
            "shuffled_sd": (sum((s - mean) ** 2 for s in sh) / (draws - 1)) ** .5,
            "ratio": real / mean, "p": (1 + low) / (draws + 1), "low": low, "draws": draws}


def run(dl, rows, **change):
    c = BASE | change
    v = voynich(dl, c)
    units = {"cantus": cantus(rows, c), "A": v["A"], "B": v["B"]}
    return {k: measure(u, c["seed"], c["draws"]) for k, u in units.items()}


def judge(own):
    checks = []
    for key, vals in TARGET.items():
        m, n = own[key], own[key]["draws"]
        se_sh = m["shuffled_sd"] / n ** .5
        for q, (target, dec) in vals.items():
            x = m[q] * (100 if q in ("real", "shuffled") else 1)
            if q in ("units", "real"):
                tol, ok = 0, x == target if dec is None else round(x, dec) == target
            else:
                half = .5 * 10 ** -dec
                if q == "shuffled":
                    se_t = se_o = 100 * se_sh
                elif q == "ratio":
                    se_t = se_o = m["ratio"] * se_sh / m["shuffled"]
                else:
                    floor = 1 / 201
                    if min(target, m["p"]) <= floor + half or max(target, m["p"]) == 1:
                        hits_t = max(round(target * 201) - 1, 0)
                        pbar = (hits_t + m["low"] + 1) / (200 + n + 2)
                        se_t, se_o = (pbar * (1 - pbar) / 200) ** .5, (pbar * (1 - pbar) / n) ** .5
                    else:
                        se_t = (m["p"] * (1 - m["p"]) / 200) ** .5
                        se_o = (m["p"] * (1 - m["p"]) / n) ** .5
                tol = 4 * (se_t ** 2 + se_o ** 2) ** .5 + half
                ok = abs(x - target) <= tol
            checks.append((f"{key} {q}", target, x, tol, ok))
    return checks


def extra_checks(checks, judged):
    c, a, b = (judged[k] for k in ("cantus", "A", "B"))
    n = c["draws"]
    # the report's tuple line
    for name, target, x, se in (
            ("tuple ratio", 1.0218554023342048, c["ratio"],
             c["ratio"] * c["shuffled_sd"] / n ** .5 / c["shuffled"]),
            ("tuple p", 0.9601990049751243, c["p"], (c["p"] * (1 - c["p"]) / n) ** .5)):
        tol = 4 * 2 ** .5 * se
        checks.append((name, target, x, tol, abs(x - target) <= tol))
    checks.append(("tuple chants", 2853, c["units"], 0, c["units"] == 2853))
    by = {name: (x, tol, ok) for name, _, x, tol, ok in checks}
    for name, target, ref in (
            ("F155 Cantus real", 20.7, "cantus real"), ("F155 Cantus shuffled", 20.3, "cantus shuffled"),
            ("F155 ratio", 1.02, "cantus ratio"), ("F155 chants", 2853, "cantus units"),
            ("F155 Voynich A ratio", .39, "A ratio"), ("F155 Voynich B ratio", .58, "B ratio")):
        x, tol, ok = by[ref]
        checks.append((name, target, x, tol, ok))
    x, tol, _ = by["cantus p"]
    tol += .005 - .0005  # printed to 2 decimals in F155
    checks.append(("F155 p", .96, x, tol, abs(x - .96) <= tol))
    checks.append(("F155 shuffle draws", 200, n, 0, n == 200))
    call = "Voynich-like" if c["ratio"] <= .7 and c["p"] < .01 else "not Voynich-like" if c["ratio"] >= .9 else "neither"
    checks.append(("call", "not Voynich-like", call, "", call == "not Voynich-like"))
    below = max(a["ratio"], b["ratio"]) < c["ratio"]
    checks.append(("A and B ratios below chant ratio", True, below, "", below))


if __name__ == "__main__":
    dl, cache, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    rows = chants(dl)
    built = [(r[3], r[4]) for r in sorted(rows, key=lambda r: r[:3])]
    cached = [(r["id"], r["v"]) for r in json.loads(cache.read_text())]

    judged = run(dl, rows, seed=1550)
    code_seed = run(dl, rows)
    checks = judge(judged)
    extra_checks(checks, judged)

    toggles = {
        "all chants, no sample": {"sample": 0},
        "sample seed 1550": {"sample_seed": 1550},
        "at least 2 lines": {"min_lines": 2},
        "file order before sampling": {"sorted": False},
        "6 does not hide a line break": {"gap_hides_break": False},
        ") and ( count as notes": {"brackets_are_notes": True},
        "delete braced letters": {"braces": "delete"},
        "keep words with other marks": {"other_words": "keep"},
        "include foldout pages": {"foldouts": True},
    }
    alt = {name: run(dl, rows, **ch) for name, ch in toggles.items()}
    spread = [run(dl, rows, sample_seed=s)["cantus"] for s in range(20)]

    out.mkdir(parents=True, exist_ok=True)
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T145", "recount", "tolerance", "deciding", "pass"])
        for n, t, x, tol, ok in checks:
            w.writerow([n, t, f"{x:.6g}" if isinstance(x, float) else x,
                        f"{tol:.6g}" if isinstance(tol, float) else tol, "yes", "yes" if ok else "no"])
    with open(out / "judged.json", "w") as f:
        json.dump({"cache_matches_csv": built == cached, "volpiano_chants": len(rows),
                   "judged_seed_1550": judged, "code_seed_7": code_seed, "toggles_seed_7": alt,
                   "sample_seeds_0_19_cantus": spread}, f, indent=1)
        f.write("\n")
    print("cache matches csv:", built == cached, "chants", len(rows))
    print("checks", len(checks), "failed", [n for n, *_, ok in checks if not ok])
    for name, r in {"code seed 7": code_seed, **alt}.items():
        print(name, " | ".join(f"{k} n={m['units']} real={m['real']:.2%} sh={m['shuffled']:.2%} "
                               f"x={m['ratio']:.4f} p={m['p']:.4f}" for k, m in r.items()))
    r = [m["ratio"] for m in spread]
    print("sample seeds 0-19: units", min(m["units"] for m in spread), max(m["units"] for m in spread),
          "real", min(m["real"] for m in spread), max(m["real"] for m in spread), "ratio", min(r), max(r))
