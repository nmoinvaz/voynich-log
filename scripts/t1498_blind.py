"""Blind pass of the T119 recount. Usage: t1498_blind.py BIBLES OUT_CSV"""
import csv, ctypes, math, random, re, sys, unicodedata
from collections import Counter

if sys.platform == "win32":
    k = ctypes.windll.kernel32
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)

LANGS = ["Latin", "Italian", "German", "Finnish", "Vietnamese"]
SHUFFLES = 100


def words(text):
    text = unicodedata.normalize("NFC", text).lower()
    kept = "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in text)
    return kept.split()


def verses(path):
    raw = open(path, encoding="utf-8").read()
    return [words(s) for s in re.findall(r"<seg\b[^>]*>(.*?)</seg>", raw, re.S)]


def mi(pairs):
    n = len(pairs)
    ab = Counter(pairs)
    a = Counter(p[0] for p in pairs)
    b = Counter(p[1] for p in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in ab.items())


def pairs(lines):
    within = [(u[-1], v[0]) for ln in lines for u, v in zip(ln, ln[1:])]
    across = [(p[-1][-1], q[0][0]) for p, q in zip(lines, lines[1:])]
    return within, across


def edge(lines, idx):
    symbol = -1 if idx == -1 else 0
    obs = [(w[symbol], i == (len(ln) - 1 if idx == -1 else 0))
           for ln in lines for i, w in enumerate(ln)]
    p = sum(f for _, f in obs) / len(obs)
    h = -p * math.log2(p) - (1 - p) * math.log2(1 - p)
    return mi(obs), h


def measure(lines, seed):
    lengths = [len(ln) for ln in lines]
    pool = [w for ln in lines for w in ln]
    obs = [mi(x) for x in pairs(lines)] + [edge(lines, 0)[0], edge(lines, -1)[0]]
    hfirst, hlast = edge(lines, 0)[1], edge(lines, -1)[1]
    rng = random.Random(seed)
    null = [0.0] * 4
    for _ in range(SHUFFLES):
        rng.shuffle(pool)
        it = iter(pool)
        shuf = [[next(it) for _ in range(n)] for n in lengths]
        for i, v in enumerate([mi(x) for x in pairs(shuf)]
                              + [edge(shuf, 0)[0], edge(shuf, -1)[0]]):
            null[i] += v / SHUFFLES
    w, a, f, l = (o - e for o, e in zip(obs, null))
    return {"kept": 100 * a / w, "first": 100 * f / hfirst, "last": 100 * l / hlast}


def main(bibles, out):
    rows = []
    for lang in LANGS:
        all_verses = verses(f"{bibles}/{lang}.xml")
        eligible = [v for v in all_verses if 3 <= len(v) <= 15]
        lines = eligible[:4000]
        flat = [w for ln in lines for w in ln]
        cuts = [flat[i:i + 8] for i in range(0, len(flat), 8)]
        real, cut = measure(lines, 1), measure(cuts, 2)
        row = {"language": lang, "eligible": len(eligible), "verses": len(lines),
               "first": f"{real['first']:.2f}", "last": f"{real['last']:.2f}",
               "kept": f"{real['kept']:.1f}", "cut_kept": f"{cut['kept']:.1f}"}
        print(row, flush=True)
        rows.append(row)
    tok = [v for v in verses(f"{bibles}/Vietnamese-tok.xml") if 3 <= len(v) <= 15]
    print("Vietnamese-tok eligible", len(tok))
    with open(out, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, rows[0].keys(), lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:3])
