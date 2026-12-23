"""Blind recount of consecutive-chunk spectral distances. Usage: t1502_blind.py DL TIMM"""
import collections, math, re, statistics, sys, unicodedata

SIZE, CAP, TOP = 2500, 8, 100

def voynich(path, ill, lang):
    words, keep = [], False
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("#"):
            continue
        head = re.match(r"<f[^.>,]+>\s*(<!.*>)?\s*$", line)
        if head:
            v = dict(re.findall(r"\$(\w)=(\w)", line))
            keep = v.get("I") == ill and v.get("L") == lang
            continue
        m = re.match(r"<f[^>]*,[^>]*>\s*(.*)", line)
        if not (keep and m):
            continue
        t = re.sub(r"<!.*?>", "", m.group(1))
        t = re.sub(r"<[-~]>", ".", t)
        t = re.sub(r"<.*?>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"@\d+;", "", t).replace("{", "").replace("}", "")
        words += [w for w in re.split(r"[.,\s]+", t) if w]
    return words

def letters(s):
    return "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in s.lower()).split()

def bible(path, book):
    import xml.etree.ElementTree as ET
    out = []
    for el in ET.parse(path).getroot().iter():
        if el.tag.endswith("seg") and el.get("id", "").startswith("b." + book + "."):
            out += letters("".join(el.itertext()))
    return out

def eigenvalues(a):
    """Jacobi rotations on a symmetric matrix."""
    n = len(a)
    for _ in range(60):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off < 1e-16:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-10:
                    continue
                th = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = math.copysign(1, th) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                rp, rq = a[p], a[q]
                app, aqq, apq = rp[p], rq[q], rp[q]
                np_ = [c * x - s * y for x, y in zip(rp, rq)]
                nq_ = [s * x + c * y for x, y in zip(rp, rq)]
                np_[p], nq_[q], np_[q], nq_[p] = app - t * apq, aqq + t * apq, 0.0, 0.0
                a[p], a[q] = np_, nq_
                for i in range(n):
                    if i != p and i != q:
                        a[i][p], a[i][q] = np_[i], nq_[i]
    return sorted(a[i][i] for i in range(n))

def spectrum(chunk):
    top = [w for w, _ in collections.Counter(chunk).most_common(TOP)]
    ix = {w: i for i, w in enumerate(top)}
    n = len(top)
    a = [[0.0] * n for _ in range(n)]
    for u, v in zip(chunk, chunk[1:]):
        if u != v and u in ix and v in ix:
            a[ix[u]][ix[v]] += 1
            a[ix[v]][ix[u]] += 1
    d = [sum(r) for r in a]
    lap = [[(1.0 if i == j and d[i] else 0.0) - (a[i][j] / math.sqrt(d[i] * d[j]) if a[i][j] else 0.0)
            for j in range(n)] for i in range(n)]
    return eigenvalues(lap)

def row(name, words):
    k = min(len(words) // SIZE, CAP)
    sp = [spectrum(words[i * SIZE:(i + 1) * SIZE]) for i in range(k)]
    ds = [statistics.fmean(abs(x - y) for x, y in zip(s, t)) for s, t in zip(sp, sp[1:])]
    print(f"{name},{len(words)},{len(ds)},{statistics.median(ds):.4f},{min(ds):.4f},{max(ds):.4f}",
          flush=True)

def main():
    dl, timm = sys.argv[1], sys.argv[2]
    z = dl + "/ivtff/ZL3b-n.txt"
    print("text,words,pairs,median,min,max")
    row("Bathing B", voynich(z, "B", "B"))
    row("Stars B", voynich(z, "S", "B"))
    row("Timm generator", [w for l in open(timm, encoding="utf-8") if not l.startswith("#")
                           for w in l.split()])
    for lang in ("Latin", "Italian", "Vietnamese"):
        for book in ("GEN", "PSA", "ISA", "JER"):
            row(f"{lang} {book}", bible(f"{dl}/bible/{lang}.xml", book))

main()
