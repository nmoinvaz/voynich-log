import csv
import random
import re
import statistics
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
OUT = Path(__file__).resolve().parent.parent / "results/t1371"
DRAWS = 200
SEED = 1371


def voynich(loader):
    pages = {"A": [], "B": []}
    cur = None
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="latin-1").splitlines():
        head = re.match(r"<f\w+>\s*(?:<!(.*)>)?", raw)
        if head:
            lang = re.search(r"\$L=(\w)", head.group(1) or "")
            cur = None
            if lang and lang.group(1) in pages:
                cur = []
                pages[lang.group(1)].append(cur)
            continue
        locus = re.match(r"<f\w+\.\w+,.(\w)\w>\s*(.*)", raw)
        if cur is None or not locus or locus.group(1) != "P":
            continue
        t = locus.group(2).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"\{[^}]*\}", "", t) if loader == "deleted" else re.sub(r"[{}]", "", t)
        t = re.sub(r"@\d+;", "*", t).replace("'", "")
        words = [w for w in re.split(r"[.,\s]+", t) if w]
        if words:
            cur.append(words[-1])
    return pages


def dante():
    pages = []
    inside = False
    cur = None
    for raw in (DL / "verse/dante.txt").read_text(encoding="utf-8-sig").splitlines():
        if raw.startswith("*** START"):
            inside = True
        elif raw.startswith("*** END"):
            break
        elif inside and raw.strip():
            s = raw.strip()
            if re.match(r"(Inferno|Purgatorio|Paradiso) . Canto ", s):
                cur = []
                pages.append(cur)
            elif cur is not None and s != s.upper():
                words = re.findall(r"[^\W\d_]+", s.lower())
                if words:
                    cur.append(words[-1])
    return pages


def share(pages, lag):
    hits = total = 0
    for p in pages:
        for a, b in zip(p, p[lag:]):
            hits += a == b
            total += 1
    return hits, total


def run(pages, k, lags):
    ends = [[w[-k:] for w in p] for p in pages]
    real = {lag: share(ends, lag) for lag in lags}
    draws = {lag: [] for lag in lags}
    rng = random.Random(SEED)
    work = [list(p) for p in ends]
    for _ in range(DRAWS):
        for p in work:
            rng.shuffle(p)
        for lag in lags:
            h, n = share(work, lag)
            draws[lag].append(h / n)
    for lag in lags:
        h, n = real[lag]
        r = h / n
        mean = statistics.fmean(draws[lag])
        ge = sum(d >= r - 1e-12 for d in draws[lag])
        yield {
            "lag": lag, "hits": h, "pairs": n, "share": r, "shuffled": mean,
            "sd": statistics.stdev(draws[lag]), "ratio": r / mean, "p": (1 + ge) / (DRAWS + 1),
        }


def main():
    rows = []
    for loader in ("kept", "deleted"):
        v = voynich(loader)
        texts = {"Dante": dante(), "A": v["A"], "B": v["B"]}
        for test, k in (("T109", 2), ("T115", 1)):
            for name, pages in texts.items():
                lags = (1, 2, 3) if test == "T109" else ((1, 2) if name == "Dante" else (1,))
                lines = sum(len(p) for p in pages)
                used = sum(1 for p in pages if p)
                for r in run(pages, k, lags):
                    rows.append({"loader": loader, "test": test, "text": name,
                                 "pages": used, "lines": lines, **r})
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "values.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: f"{x:.8f}" if isinstance(x, float) else x for k, x in r.items()})


main()
