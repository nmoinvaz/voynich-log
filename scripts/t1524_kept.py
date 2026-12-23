"""T1524: T119's kept share with all within-line pairs, many shuffles and a block-bootstrap interval.
Usage: t1524_kept.py REPO BIBLES OUT DL [LANG ...]   (the argument order T119's imports read)"""
import csv
import hashlib
import json
import math
import random
import sys
from collections import Counter
from operator import add
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import vx  # noqa: E402
from t101_104 import edge_info  # noqa: E402
from t106_verse import verse_pages  # noqa: E402
from t117_122 import verses  # noqa: E402

BLOCK, BOOTS, POINT_SHUFFLES, BOOT_SHUFFLES = 100, 200, 1000, 100
# T119's logged row (verses, last info %, kept %) and its line number in results/t117_122.md
LOGGED = {"Latin": (4000, "1.1", "45", 29), "Italian": (4000, "0.6", "32", 30),
          "German": (4000, "1.0", "122", 31), "Finnish": (4000, "1.0", "43", 32),
          "Vietnamese": (3358, "0.8", "41", 33)}
# T1498's 1,000 seed sets: how many gave kept <= 50% and kept >= 80% (results/t1498/spread.csv)
SEEDS = {"Latin": (803, 5), "Italian": (980, 0), "German": (0, 857), "Finnish": (741, 18),
         "Vietnamese": (880, 0)}


def mi_codes(joint, k):
    """Mutual information in bits of a {x * k + y: count} table."""
    a, b, n = [0] * k, [0] * k, 0
    for c, v in joint.items():
        x, y = divmod(c, k); a[x] += v; b[y] += v; n += v
    s = 0.0
    for c, v in joint.items():
        x, y = divmod(c, k); s += v * math.log2(v * n / (a[x] * b[y]))
    return s / n


def excess(pairs, weights, k, shuffles, rng):
    """MI of the pairs minus its mean over shuffles of the second letters. A pair of weight w counts
    w times but moves as one item, so its copies stay together in every shuffle."""
    order = sorted((i for i, w in enumerate(weights) if w), key=weights.__getitem__)
    xk = [pairs[i][0] * k for i in order]; ys = [pairs[i][1] for i in order]
    groups, start = [], 0
    for i in range(1, len(order) + 1):
        if i == len(order) or weights[order[i]] != weights[order[start]]:
            groups.append((weights[order[start]], start, i)); start = i

    def mi():
        codes = list(map(add, xk, ys)); joint = Counter()
        for w, a, b in groups:
            for c, v in Counter(codes[a:b]).items():
                joint[c] += w * v
        return mi_codes(joint, k)

    real, base = mi(), 0.0
    for _ in range(shuffles):
        rng.shuffle(ys); base += mi()
    return real - base / shuffles


def quantile(values, q):
    v = sorted(values); h = q * (len(v) - 1); i = int(h)
    return v[i] + (h - i) * (v[min(i + 1, len(v) - 1)] - v[i])


def collect(pages, per=30):
    """(first letter pair, verse of the left word) within verses, and across verses on one page."""
    within, across = [], []
    for i, p in enumerate(pages):
        verse = i * per
        for (_, u0), (b1, u1) in zip(p, p[1:]):
            (across if b1 == "line" else within).append(((u0[-1], u1[0]), verse))
            verse += b1 == "line"
    return within, across


def estimate(within, across, n_blocks, draws, k, tag, point_shuffles, boot_shuffles, naive=True):
    """within and across are lists of ((x, y), block or None). Returns the point estimate and the
    replicates, with copies kept together and, when naive, also with copies shuffled apart."""
    def one(pairs, weights, shuffles, key):
        return excess(pairs, weights, k, shuffles, random.Random(f"{tag}|{key}"))

    wp, ap = [p for p, _ in within], [p for p, _ in across]
    ew = one(wp, [1] * len(wp), point_shuffles, "point|wi")
    ea = one(ap, [1] * len(ap), point_shuffles, "point|ac")
    reps = []
    for n, draw in enumerate(draws):
        row = {}
        for side, data in (("wi", within), ("ac", across)):
            pairs = [p for p, _ in data]
            weights = [draw.get(b, 0) for _, b in data]
            row[side] = one(pairs, weights, boot_shuffles, f"copy|{n}|{side}")
            if naive:
                loose = [p for p, w in zip(pairs, weights) for _ in range(w)]
                row["naive_" + side] = one(loose, [1] * len(loose), boot_shuffles, f"naive|{n}|{side}")
        reps.append(row)
    return ew, ea, reps


def block_draws(n_blocks, boots, tag):
    rng = random.Random(f"{tag}|draw")
    return [Counter(rng.randrange(n_blocks) for _ in range(n_blocks)) for _ in range(boots)]


def place(lo, hi):
    if hi <= 0.5:
        return "at or under 50%"
    if lo >= 0.8:
        return "at or over 80%"
    if lo <= 0.5 and hi >= 0.8:
        return "straddles 50% and 80%"
    if lo <= 0.5:
        return "straddles 50%"
    if hi >= 0.8:
        return "straddles 80%"
    return "between the bars"


def language(name, bibles):
    vs = verses(name); pages = verse_pages(vs)
    within, across = collect(pages)
    last = edge_info(mx.lines(pages))[1]
    letters = sorted({c for p, _ in within + across for c in p})
    code = {c: i for i, c in enumerate(letters)}; k = len(letters)
    enc = lambda p: (code[p[0]], code[p[1]])
    n_blocks = (len(vs) + BLOCK - 1) // BLOCK
    w = [(enc(p), v // BLOCK) for p, v in within]
    # an across pair whose two verses fall in different blocks belongs to no block
    a = [(enc(p), v // BLOCK if v // BLOCK == (v + 1) // BLOCK else None) for p, v in across]
    tag = f"t1524|{name}"
    ew, ea, reps = estimate(w, a, n_blocks, block_draws(n_blocks, BOOTS, tag), k, tag,
                            POINT_SHUFFLES, BOOT_SHUFFLES)

    kept = [r["ac"] / r["wi"] for r in reps]; loose = [r["naive_ac"] / r["naive_wi"] for r in reps]
    lo, hi = quantile(kept, 0.025), quantile(kept, 0.975)
    r6 = lambda x: round(x, 6)
    row = {"language": name, "verses": len(vs), "blocks": n_blocks, "letters": k,
           "within_pairs": len(w), "across_pairs": len(a),
           "across_pairs_in_blocks": sum(b is not None for _, b in a),
           "excess_within": r6(ew), "excess_across": r6(ea), "kept": r6(ea / ew),
           "lo": r6(lo), "hi": r6(hi), "boot_median": r6(quantile(kept, 0.5)),
           "place": place(lo, hi), "last_info": r6(last),
           "replicates_le50": sum(x <= 0.5 for x in kept), "replicates_ge80": sum(x >= 0.8 for x in kept),
           "nonpositive_within": sum(r["wi"] <= 0 for r in reps),
           "naive_lo": r6(quantile(loose, 0.025)), "naive_hi": r6(quantile(loose, 0.975)),
           "naive_median": r6(quantile(loose, 0.5)),
           "t1498_seeds_le50": SEEDS[name][0], "t1498_seeds_ge80": SEEDS[name][1],
           "sha256": hashlib.sha256((bibles / f"{name}.xml").read_bytes()).hexdigest()}
    row["naive_place"] = place(row["naive_lo"], row["naive_hi"])

    checks = []
    n_log, last_log, kept_log, line = LOGGED[name]

    def check(what, want, got, where):
        checks.append([name, what, want, got, "pass" if want == got else "FAIL", where])

    at = f"results/t117_122.md:{line}"
    check("verse count", n_log, len(vs), at)
    check("T119 last info %", last_log, f"{100 * last:.1f}", at)
    check("T119 kept % (its code, its seeds)", kept_log, f"{100 * mx.retention(pages, {'line'})[0]:.0f}", at)
    for side, data, raw in (("within", w, within), ("across", a, across)):
        mine = mi_codes(Counter(x * k + y for (x, y), _ in data), k)
        check(f"{side} MI against mx.mi", f"{mx.mi([p for p, _ in raw]):.9f}", f"{mine:.9f}",
              "scripts/mx.py:mi")
    check("within pairs = words - verses", sum(map(len, vs)) - len(vs), len(w), "scripts/t1524_kept.py:collect")
    check("across pairs = verses - pages", len(vs) - len(pages), len(a), "scripts/t1524_kept.py:collect")
    rows = [[name, n] + [r6(r[s]) for s in ("wi", "ac", "naive_wi", "naive_ac")] for n, r in enumerate(reps)]
    return row, checks, rows


def call(rows):
    sense = sum(r["hi"] <= 0.5 and r["last_info"] >= 0.01 for r in rows)
    no = sum(r["lo"] >= 0.8 for r in rows)
    verdict = "sense-unit-like" if sense >= 4 else "not sense-unit-like" if no >= 4 else "undecided"
    return {"sense_languages": sense, "not_languages": no, "call": verdict}


def write_csv(path, head, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4])
    bibles, out = Path(sys.argv[2]), Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    names = sys.argv[5:] or vx.LANGS5
    rows, checks, reps = [], [], []
    for name in names:
        row, c, r = language(name, bibles)
        rows.append(row); checks += c; reps += r
        print(f"{name}: kept {row['kept']:.1%} [{row['lo']:.1%}, {row['hi']:.1%}] last {row['last_info']:.3%}",
              flush=True)
    write_csv(out / "intervals.csv", list(rows[0]), [list(r.values()) for r in rows])
    write_csv(out / "checks.csv", ["language", "check", "expected", "got", "verdict", "where"], checks)
    write_csv(out / "replicates.csv",
              ["language", "replicate", "excess_within", "excess_across", "naive_within", "naive_across"], reps)
    if len(names) == len(vx.LANGS5):
        naive = [dict(r, lo=r["naive_lo"], hi=r["naive_hi"]) for r in rows]
        (out / "call.json").write_text(json.dumps({"rule": call(rows), "naive_bootstrap": call(naive)}, indent=1) + "\n")
