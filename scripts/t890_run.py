"""T890. Do p and f words on a paragraph's first line sit together?

Plan: results/t890/plan.md.
Usage: t890_run.py IVTFF_DIR OUTDIR gate|score
"""
import csv
import hashlib
import importlib.util
import random
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

spec = importlib.util.spec_from_file_location("t442", Path(__file__).with_name("t442_ivtff.py"))
t442 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t442)

FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
LOCUS = re.compile(r"^<(f\d+[rv]\d?)\.(\d+),.P.>\s*(.*)$")
BINS = 5
FLAT = (1.0,) * BINS
PEAKED = (0.6, 1.0, 1.2, 1.6, 0.6)
DRAWS = 200
CASES = (  # name, position profile, p/f share paired, t share paired, verdict counted, bar, at most
    ("flat null", FLAT, 0.0, 0.0, "supported", 10, True),
    ("position null", PEAKED, 0.0, 0.0, "supported", 10, True),
    ("p/f pairing", PEAKED, 0.4, 0.0, "supported", 160, False),
    ("p/f and t pairing", PEAKED, 0.4, 0.4, "explained-by-control", 160, False),
)


def has_pf(word):
    return "p" in word or "f" in word


MARKS = {"p/f": has_pf,
         "t": lambda w: "t" in w and not has_pf(w),
         "k": lambda w: "k" in w and not has_pf(w)}


def words_of(text):
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if w]


def first_lines(path, join_commas=False):
    """Words after the opener of every paragraph first line with 3 or more of them."""
    out = []
    for raw in path.read_text(encoding="ascii").splitlines():
        m = LOCUS.match(raw)
        if not m or "<%>" not in m[3]:
            continue
        slots = words_of(m[3].replace(",", "") if join_commas else m[3])[1:]
        if len(slots) >= 3:
            out.append(slots)
    return out


def margins(lines, mark):
    return [(len(s), k) for s in lines if (k := sum(map(mark, s)))]


def bin_of(i, n):
    return int((i + 0.5) * BINS / n)


def elementary(x, k):
    """Row i holds the elementary symmetric polynomials 0..k of the first i values."""
    rows = [[1.0] + [0.0] * k]
    for v in x:
        p = rows[-1]
        rows.append([p[0]] + [p[j] + v * p[j - 1] for j in range(1, k + 1)])
    return rows


@lru_cache(maxsize=None)
def inclusion(n, k, weights):
    x = [weights[bin_of(i, n)] for i in range(n)]
    pre = elementary(x, k)
    suf = elementary(x[::-1], k)[::-1]
    z = pre[n][k]
    return [x[i] * sum(pre[i][a] * suf[i + 1][k - 1 - a] for a in range(k)) / z for i in range(n)]


def pair_inclusion(n, k, weights):
    """Chance that places i and i+1 are both marked, for each i."""
    if k < 2:
        return [0.0] * (n - 1)
    x = [weights[bin_of(i, n)] for i in range(n)]
    pre = elementary(x, k)
    suf = elementary(x[::-1], k)[::-1]
    z = pre[n][k]
    return [x[i] * x[i + 1] * sum(pre[i][a] * suf[i + 2][k - 2 - a] for a in range(k - 1)) / z
            for i in range(n - 1)]


def expected_bins(lines, weights):
    exp = [0.0] * BINS
    for (n, k), count in Counter(lines).items():
        for i, p in enumerate(inclusion(n, k, weights)):
            exp[bin_of(i, n)] += count * p
    return exp


def fit(lines, obs):
    """Bin weights whose expected marked count per bin matches obs, and the largest miss."""
    w = FLAT
    for _ in range(1000):
        exp = expected_bins(lines, w)
        new = [w[b] * obs[b] / exp[b] for b in range(BINS)]
        scale = BINS / sum(new)
        new = tuple(v * scale for v in new)
        done = max(abs(a - b) for a, b in zip(new, w)) < 1e-6
        w = new
        inclusion.cache_clear()
        if done:
            break
    miss = max(abs(e - o) / o for e, o in zip(expected_bins(lines, w), obs) if o)
    inclusion.cache_clear()
    return w, miss


@lru_cache(maxsize=None)
def pair_dist(n, k, weights):
    states = {(0, 0, 0): 1.0}
    for i in range(n):
        v = weights[bin_of(i, n)]
        nxt = Counter()
        for (c, last, a), p in states.items():
            nxt[c, 0, a] += p
            if c < k:
                nxt[c + 1, 1, a + last] += p * v
        states = nxt
    total = Counter()
    for (c, _, a), p in states.items():
        if c == k:
            total[a] += p
    z = sum(total.values())
    return tuple((a, p / z) for a, p in sorted(total.items()))


def null(lines, weights):
    dist = [1.0]
    for n, k in lines:
        d = pair_dist(n, k, weights)
        new = [0.0] * (len(dist) + d[-1][0])
        for a, p in enumerate(dist):
            for b, q in d:
                new[a + b] += p * q
        dist = new
    pair_dist.cache_clear()
    mean = sum(a * p for a, p in enumerate(dist))
    var = sum((a - mean) ** 2 * p for a, p in enumerate(dist))
    return dist, mean, var ** 0.5


def score(lines, positions):
    """Pairs, expectation and tail for margins with the marked places of each line."""
    obs = [0.0] * BINS
    a = 0
    for (n, _), pos in zip(lines, positions):
        for i in pos:
            obs[bin_of(i, n)] += 1
        a += sum(i + 1 in pos for i in pos)
    w, miss = fit(lines, obs)
    dist, mean, sd = null(lines, w)
    return dict(pairs=a, expected=mean, sd=sd, oe=a / mean, p=sum(dist[a:]),
                upper=(a + 1.645 * sd) / mean, weights=w, miss=miss, obs=obs)


def draw(rng, n, k, weights, paired):
    free = list(range(n))
    chosen = []
    if paired and k >= 2:
        w = [weights[bin_of(i, n)] * weights[bin_of(i + 1, n)] for i in range(n - 1)]
        i = rng.choices(range(n - 1), w)[0]
        chosen = [i, i + 1]
        free = [j for j in free if j not in chosen]
    while len(chosen) < k:
        j = rng.choices(free, [weights[bin_of(i, n)] for i in free])[0]
        chosen.append(j)
        free.remove(j)
    return set(chosen)


def first_part(r):
    return r["oe"] >= 1.15 and r["p"] <= 0.01


def verdict(pf, t):
    """pf, t: one score per transcription."""
    if all(map(first_part, pf)):
        if all(b["oe"] - 1 < (a["oe"] - 1) / 2 for a, b in zip(pf, t)):
            return "supported"
        return "explained-by-control"
    if all(r["upper"] < 1.12 for r in pf):
        return "refuted"
    return "undecided"


def write(path, header, rows):
    with path.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def t442_margins(path, mark):
    out = []
    for r in t442.read(path)[1]:
        slots = ["".join(u) for u in r["toks"]][1:]
        if r["ltype"].startswith("P") and "<%>" in r["raw"] and len(slots) >= 3 and (k := sum(map(mark, slots))):
            out.append((len(slots), k))
    return out


def gate(data, outdir):
    books = {name: first_lines(data / f) for name, f in FILES.items()}
    marg = {(name, m): margins(books[name], MARKS[m]) for name in FILES for m in ("p/f", "t")}

    rows = []
    for (name, m), lines in marg.items():
        _, mean, sd = null(lines, FLAT)
        rows.append([name, m, len(lines), sum(k >= 2 for _, k in lines), sum(k for _, k in lines),
                     sum(n for n, _ in lines), max(n for n, _ in lines), f"{mean:.2f}", f"{sd:.2f}"])
    write(outdir / "margins.csv",
          ["reading", "mark", "lines", "lines_k2", "marked", "slots", "max_slots", "expected_flat", "sd_flat"], rows)

    checks = []
    for name, f in FILES.items():
        checks.append([name, "sha256", sha(data / f)])
        differ = sum(t442_margins(data / f, MARKS[m]) != marg[name, m] for m in ("p/f", "t"))
        checks.append([name, "marks whose margins differ from the T442 reader", differ])
        texts = [m[3] for raw in (data / f).read_text(encoding="ascii").splitlines()
                 if (m := LOCUS.match(raw)) and "<%>" in m[3]]
        checks.append([name, "first lines", len(texts)])
        checks.append([name, "first lines with a word before <%>",
                       sum(bool(words_of(t[:t.index("<%>")])) for t in texts)])

    rows, worst = [], 0.0
    for case, profile, q, qt, wanted, bar, at_most in CASES:
        rng = random.Random(f"890:{case}")
        got, alone = Counter(), Counter()
        for _ in range(DRAWS):
            res = {}
            for m, share in (("p/f", q), ("t", qt)):
                res[m] = []
                for name in FILES:
                    lines = marg[name, m]
                    pos = [draw(rng, n, k, profile, rng.random() < share) for n, k in lines]
                    res[m].append(score(lines, pos))
                    worst = max(worst, res[m][-1]["miss"])
            got[verdict(res["p/f"], res["t"])] += 1
            alone.update(name for name, r in zip(FILES, res["p/f"]) if first_part(r))
        ok = got[wanted] <= bar if at_most else got[wanted] >= bar
        rows.append([case, DRAWS, got["supported"], got["explained-by-control"], got["refuted"], got["undecided"],
                     alone["ZL"], alone["IT2a"], wanted, ("<=" if at_most else ">=") + str(bar),
                     "pass" if ok else "fail"])
        print(rows[-1], flush=True)
    write(outdir / "gate.csv",
          ["case", "draws", "supported", "explained_by_control", "refuted", "undecided", "zl_alone_first_part",
           "it2a_alone_first_part", "counted", "bar", "result"], rows)
    checks.append(["both", "largest relative miss of a position fit in the gate", f"{worst:.1e}"])
    write(outdir / "checks.csv", ["reading", "check", "value"], checks)


def positions(lines, mark):
    keep = [s for s in lines if any(map(mark, s))]
    return margins(lines, mark), [{i for i, w in enumerate(s) if mark(w)} for s in keep]


def row(label, mark, lines, r):
    return [label, mark, len(lines), r["pairs"], f"{r['expected']:.2f}", f"{r['sd']:.2f}", f"{r['oe']:.4f}",
            f"{r['p']:.6f}", f"{r['upper']:.4f}"]


SCORE_HEADER = ["reading", "mark", "lines", "pairs", "expected", "sd", "oe", "p", "upper"]


def gaps(path, weights):
    """Observed and expected p/f pairs by the separator between the two words."""
    seen, exp, n_pairs = Counter(), Counter(), Counter()
    for r in t442.read(path)[1]:
        slots = ["".join(u) for u in r["toks"]][1:]
        if not (r["ltype"].startswith("P") and "<%>" in r["raw"] and len(slots) >= 3):
            continue
        marked = [has_pf(w) for w in slots]
        k = sum(marked)
        if not k:
            continue
        for i, p in enumerate(pair_inclusion(len(slots), k, weights)):
            sep = {"-": "drawing gap", ".": "space", ",": "comma"}[r["seps"][i + 2]]
            n_pairs[sep] += 1
            exp[sep] += p
            seen[sep] += marked[i] and marked[i + 1]
    return [(sep, n_pairs[sep], seen[sep], exp[sep]) for sep in ("space", "comma", "drawing gap")]


def run_score(data, outdir):
    with (outdir / "gate.csv").open() as f:
        passed = all(r["result"] == "pass" for r in csv.DictReader(f))
    if not passed:
        (outdir / "verdict.txt").write_text("control-failed\n")
        return
    res, rows, profile, gap_rows = {}, [], [], []
    for name, f in FILES.items():
        lines = first_lines(data / f)
        for m, mark in MARKS.items():
            marg, pos = positions(lines, mark)
            r = res[name, m] = score(marg, pos)
            rows.append(row(name, m, marg, r))
            slots_per_bin = Counter(bin_of(i, n) for n, _ in marg for i in range(n))
            for b in range(BINS):
                profile.append([name, m, b + 1, int(r["obs"][b]), slots_per_bin[b],
                                f"{r['obs'][b] / slots_per_bin[b]:.4f}", f"{r['weights'][b]:.4f}"])
        got = gaps(data / f, res[name, "p/f"]["weights"])
        assert abs(sum(e for *_, e in got) - res[name, "p/f"]["expected"]) < 1e-6
        assert sum(o for _, _, o, _ in got) == res[name, "p/f"]["pairs"]
        gap_rows += [[name, sep, n, o, f"{e:.2f}", f"{o / e:.4f}" if e else ""] for sep, n, o, e in got]
    joined = []
    for name, f in FILES.items():
        lines = first_lines(data / f, join_commas=True)
        for m in ("p/f", "t"):
            marg, pos = positions(lines, MARKS[m])
            joined.append(row(name, m, marg, score(marg, pos)))
    write(outdir / "results.csv", SCORE_HEADER, [r for r in rows if r[1] != "k"])
    write(outdir / "beside_k.csv", SCORE_HEADER, [r for r in rows if r[1] == "k"])
    write(outdir / "beside_commas_joined.csv", SCORE_HEADER, joined)
    write(outdir / "beside_gaps.csv", ["reading", "separator", "adjacent_places", "pairs", "expected", "oe"], gap_rows)
    write(outdir / "profile.csv", ["reading", "mark", "fifth", "marked", "slots", "share", "weight"], profile)
    out = verdict([res[n, "p/f"] for n in FILES], [res[n, "t"] for n in FILES])
    (outdir / "verdict.txt").write_text(out + "\n")
    print(out)


def main():
    data, outdir, stage = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    outdir.mkdir(parents=True, exist_ok=True)
    {"gate": gate, "score": run_score}[stage](data, outdir)


if __name__ == "__main__":
    main()
