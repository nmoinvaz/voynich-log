"""Recount of line-final m stems and their mid-line endings. Usage: t1362_recount.py OUTDIR"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ZL = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
LOCUS = re.compile(r"^<f[^.>]+\.\w+,(\S\w\w)[^>]*>\s*(.*)$")


def lines():
    for raw in ZL.read_text(encoding="latin-1").splitlines():
        m = LOCUS.match(raw)
        if not m or m[1][1] != "P":
            continue
        t = re.sub(r"<!.*?>", "", m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t).replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,\s]+", t) if w]
        if words:
            yield words


def clean(w):
    return re.fullmatch("[a-z]+", w) is not None


def main(out):
    mid, m_stems, other = Counter(), Counter(), Counter()
    for ws in lines():
        mid.update(w for w in ws[1:-1] if clean(w))
        last = ws[-1]
        if clean(last) and len(last) > 1:
            (m_stems if last[-1] == "m" else other)[last[:-1]] += 1

    cache = {}

    def rests(stem):
        if stem not in cache:
            c = Counter()
            for w, n in mid.items():
                if w.startswith(stem) and 1 <= len(w) - len(stem) <= 4:
                    c[w[len(stem):]] += n
            cache[stem] = c
        return cache[stem]

    def pool(stems):
        c = Counter()
        for s, n in stems.items():
            for r, k in rests(s).items():
                c[r] += n * k
        return c

    a, b = pool(m_stems), pool(other)
    share = lambda c, e: 100 * c[e] / sum(c.values()) if c else 0.0
    groups = defaultdict(Counter), defaultdict(Counter)
    for g, stems in zip(groups, (m_stems, other)):
        for s, n in stems.items():
            g[s[-1]][s] += n
    matched, num, den = {}, 0.0, 0
    for k, stems in sorted(groups[0].items(), key=lambda x: -sum(x[1].values())):
        n = sum(stems.values())
        x, y = share(pool(stems), "iin"), share(pool(groups[1].get(k, {})), "iin")
        matched[k] = {"n": n, "m": x, "other": y, "diff": x - y,
                      "other_stems": sum(groups[1].get(k, {}).values())}
        num += n * (x - y)
        den += n
    res = {
        "m_words": sum(m_stems.values()),
        "other_words": sum(other.values()),
        "top_m": a.most_common(1)[0][0],
        "t186": {e: [share(a, e), share(b, e), share(a, e) - share(b, e)]
                 for e in ["iin", "r", "l", "in", "ir", "m", "iiin", "n"]},
        "top8": [e for e, _ in a.most_common(8)],
        "matched": matched,
        "weighted": num / den,
    }
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "recount.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


main(sys.argv[1])
