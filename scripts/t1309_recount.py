import os
import random
import re
import sys

DATA = os.path.expanduser("~/Source/voynich-log/dl/ivtff")
EDITIONS = (("ZL", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
NPERM = 10000
BENCHES = ("cth", "ckh", "cph", "cfh", "ch", "sh")
TOKEN = re.compile(r"@\d+;|" + "|".join(BENCHES) + r"|[a-zA-Z?]")
LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+),(.)(\w\w)[^>]*>\s+(.*)$")


def clean(text):
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    return re.sub(r"[{}']", "", text).strip()


def rings(path):
    out, page, cur = [], None, None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LOCUS.match(line.rstrip("\n"))
            if not m or m.group(4) != "Lz":
                continue
            if m.group(3) == "@" or m.group(1) != page:
                page = m.group(1)
                cur = {"page": page, "start": m.group(2), "labels": []}
                out.append(cur)
            cur["labels"].append(clean(m.group(5)))
    return [r for r in out if len(r["labels"]) >= 8]


def glyphs(label):
    return TOKEN.findall(label)


COUNTS = (
    ("i", lambda s: s.count("i")),
    ("e", lambda s: s.count("e")),
    ("glyphs", lambda s: len(glyphs(s))),
)


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i : j + 1]:
            out[k] = (i + j) / 2 + 1
        i = j + 1
    return out


def prepare(values):
    """Centered value ranks and position weights whose dot product is Spearman rho."""
    n = len(values)
    mean = (n + 1) / 2
    y = [r - mean for r in ranks(values)]
    x = [i + 1 - mean for i in range(n)]
    norm = (sum(a * a for a in x) * sum(b * b for b in y)) ** 0.5
    if not norm:
        return [0.0] * n, y
    return [a / norm for a in x], y


def test(series, seed, nperm=NPERM):
    prep = [prepare(v) for v in series]
    rhos = [sum(a * b for a, b in zip(x, y)) for x, y in prep]
    observed = sum(map(abs, rhos)) / len(rhos)
    rng = random.Random(seed)
    hits = 0
    for _ in range(nperm):
        total = 0.0
        for x, y in prep:
            rng.shuffle(y)
            total += abs(sum(a * b for a, b in zip(x, y)))
        hits += total / len(prep) >= observed - 1e-12
    return {
        "rhos": rhos,
        "mean_abs": observed,
        "signed": sum(rhos) / len(rhos),
        "rising": sum(r > 1e-12 for r in rhos),
        "p": (1 + hits) / (1 + nperm),
    }


def control(rs):
    series = [[s.count("i") for s in r["labels"]] for r in rs]
    where = [(a, b) for a, v in enumerate(series) for b in range(len(v))]
    for seed in range(10):
        planted = [list(v) for v in series]
        for a, b in random.Random(1000 + seed).sample(where, len(where) // 2):
            planted[a][b] += b // 4
        yield seed, test(planted, 2000 + seed)


def main():
    nperm = int(sys.argv[1]) if len(sys.argv) > 1 else NPERM
    loaded = {name: rings(os.path.join(DATA, f)) for name, f in EDITIONS}
    for name, rs in loaded.items():
        sizes = [len(r["labels"]) for r in rs]
        print(f"{name}\trings\t{len(rs)}\tlabels\t{sum(sizes)}\tsizes\t{','.join(map(str, sizes))}")
        print(f"{name}\tstarts\t" + ",".join(f"{r['page']}.{r['start']}" for r in rs))
    for name, rs in loaded.items():
        for k, (count, fn) in enumerate(COUNTS):
            res = test([[fn(s) for s in r["labels"]] for r in rs], 10 + k, nperm)
            print(f"{name}\t{count}\tmean_abs\t{res['mean_abs']:.6f}\tsigned\t{res['signed']:.6f}"
                  f"\trising\t{res['rising']}\tp\t{res['p']:.6f}")
            print(f"{name}\t{count}\trhos\t" + ",".join(f"{r:.4f}" for r in res["rhos"]))
    if nperm == NPERM:
        flagged = 0
        for seed, res in control(loaded["ZL"]):
            ok = res["p"] < 0.05 / 3 and res["mean_abs"] >= 0.3
            flagged += ok
            print(f"control\t{seed}\tmean_abs\t{res['mean_abs']:.6f}\tp\t{res['p']:.6f}\t{int(ok)}")
        print(f"control\tflagged\t{flagged}")


if __name__ == "__main__":
    main()
