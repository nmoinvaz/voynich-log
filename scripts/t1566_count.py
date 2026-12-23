"""Recount of edge MI excess and hapax share. Usage: t1566_count.py OUT.json [options]"""
import argparse, json, math, random, re, statistics, unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

HOME = Path.home()
DL = HOME / "Source/voynich-log/dl"
TIMM = HOME / "Source/voynich-research/voynich_phase6/data/timm_generated_text.txt"
BIBLES = ["Latin", "Italian", "German", "Finnish", "Vietnamese"]


def voynich(braces):
    pages, lang = {}, {}
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="latin-1").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            m = re.search(r"\$L=(\w)", head[2])
            lang[head[1]] = m[1] if m else None
            continue
        m = re.match(r"<(f\w+)\.\w+,.(\w)\w?>\s+(.*)", raw)
        if not m or m[2] != "P":
            continue
        s = re.sub(r"<!.*?>", "", m[3])
        s = re.sub(r"<[-~]>", ".", s)
        s = re.sub(r"<.*?>", "", s)
        if braces == "delete":
            s = re.sub(r"\{.*?\}", "", s)
        s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", s)
        s = re.sub(r"@\d+;?", "", s).replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,\s]+", s) if re.fullmatch("[a-z]+", w)]
        if words:
            pages.setdefault(m[1], []).append(words)
    return {L: [u for p, u in pages.items() if lang.get(p) == L] for L in "AB"}


def chunk(words, size):
    return [[words[i:i + size]] for i in range(0, len(words), size)]


def timm():
    return [w for l in TIMM.read_text().splitlines() if not l.startswith("#") for w in l.split()]


def bible(name, limit=60000):
    words = []
    for seg in ET.parse(DL / f"bible/{name}.xml").getroot().iter("seg"):
        t = unicodedata.normalize("NFC", "".join(seg.itertext())).lower()
        words += re.findall(r"[^\W\d_]+", t)
        if len(words) >= limit:
            break
    return words[:limit]


def mi(pairs):
    n = len(pairs)
    joint = Counter(pairs)
    a, b = Counter(), Counter()
    for (x, y), c in joint.items():
        a[x] += c
        b[y] += c
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in joint.items())


def edge_pairs(pages):
    return [(u[i][-1], u[i + 1][0]) for p in pages for u in p for i in range(len(u) - 1)]


def shuffled(pages, rng):
    out = []
    for p in pages:
        flat = [w for u in p for w in u]
        rng.shuffle(flat)
        it = iter(flat)
        out.append([[next(it) for _ in u] for u in p])
    return out


def measure(pages, draws, sd_draws, seed):
    real = mi(edge_pairs(pages))
    rng = random.Random(seed)
    null = [mi(edge_pairs(shuffled(pages, rng))) for _ in range(draws)]
    rng = random.Random(seed + 1)
    many = [mi(edge_pairs(shuffled(pages, rng))) for _ in range(sd_draws)]
    words = [w for p in pages for u in p for w in u]
    shares = [sum(c == 1 for c in Counter(words[i:i + 10000]).values()) / 10000
              for i in range(0, len(words) - 9999, 10000)]
    return {"pages": len(pages), "units": sum(len(p) for p in pages), "tokens": len(words),
            "pairs": len(edge_pairs(pages)), "mi": real, "excess": real - statistics.mean(null),
            "excess_many": real - statistics.mean(many), "sd": statistics.stdev(many),
            "hapax": statistics.mean(shares), "hapax_samples": shares}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--sd-draws", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1566)
    a = ap.parse_args()
    res = {}
    for braces, tag in (("keep", ""), ("delete", " (braces deleted)")):
        for L, pages in voynich(braces).items():
            res[f"Voynich {L}{tag}"] = measure(pages, 5, a.sd_draws, a.seed)
    res["Timm"] = measure(chunk(timm(), 300), 5, a.sd_draws, a.seed)
    for name in BIBLES:
        res[name] = measure(chunk(bible(name), 300), 5, a.sd_draws, a.seed)
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    print(f"{'text':28}{'tokens':>8}{'mi':>8}{'excess':>8}{'many':>8}{'sd':>8}{'hapax':>8}")
    for k, r in res.items():
        print(f"{k:28}{r['tokens']:8}{r['mi']:8.3f}{r['excess']:8.3f}{r['excess_many']:8.3f}"
              f"{r['sd']:8.4f}{100 * r['hapax']:8.2f}")


main()
