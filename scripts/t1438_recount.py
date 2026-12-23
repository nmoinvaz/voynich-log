import json, math, os, re, sys, unicodedata
import xml.etree.ElementTree as ET
from collections import Counter

DL = os.path.expanduser("~/Source/voynich-log/dl")
LANGS = ["Latin", "Italian", "Finnish", "German", "Vietnamese"]
CROSS = [("Latin", "Italian"), ("Italian", "Finnish"), ("Latin", "Finnish"), ("Italian", "German"),
         ("Latin", "German"), ("Finnish", "German"), ("Italian", "Vietnamese"),
         ("German", "Vietnamese"), ("Latin", "Vietnamese"), ("Finnish", "Vietnamese")]
N, TOP = 5500, 100


def bible(lang):
    text = " ".join("".join(s.itertext()) for s in ET.parse(f"{DL}/bible/{lang}.xml").iter("seg"))
    words, cur = [], []
    for ch in text.lower() + " ":
        if unicodedata.category(ch)[0] in "LM":
            cur.append(ch)
        elif cur:
            words.append("".join(cur))
            cur = []
    return words[:60000]


def voynich(delete_braces):
    out = {"A": [], "B": []}
    lang = None
    for line in open(f"{DL}/ivtff/ZL3b-n.txt", encoding="utf-8", errors="replace"):
        if line.startswith("#"):
            continue
        head = re.match(r"<f\w+>\s*(<!.*>)?", line)
        if head:
            m = re.search(r"\$L=(\w)", line)
            lang = m.group(1) if m else None
            continue
        m = re.match(r"<f[^,>]+,.(\w)\w[^>]*>\s*(.*)", line)
        if not m or m.group(1) != "P" or lang not in out:
            continue
        t = m.group(2).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        if delete_braces:
            t = re.sub(r"\{[^}]*\}", "", t)
        else:
            t = t.replace("{", "").replace("}", "")
        out[lang] += [w for w in re.split(r"[.,\s]+", t) if w and "?" not in w]
    return out


def eigenvalues(a):
    n = len(a)
    a = [row[:] for row in a]
    for _ in range(60):
        off = math.sqrt(sum(a[i][j] ** 2 for i in range(n) for j in range(n) if i != j))
        if off < 1e-9:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if abs(apq) < 1e-13:
                    continue
                th = (a[q][q] - a[p][p]) / (2 * apq)
                t = math.copysign(1, th) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                rp, rq = a[p], a[q]
                for k in range(n):
                    x, y = rp[k], rq[k]
                    rp[k], rq[k] = c * x - s * y, s * x + c * y
                for k in range(n):
                    r = a[k]
                    x, y = r[p], r[q]
                    r[p], r[q] = c * x - s * y, s * x + c * y
    return sorted(a[i][i] for i in range(n))


def spectrum(words):
    top = [w for w, _ in Counter(words).most_common(TOP)]
    idx = {w: i for i, w in enumerate(top)}
    n = len(top)
    vec = [[0] * (2 * n) for _ in range(n)]
    for a, b in zip(words, words[1:]):
        if a in idx and b in idx:
            vec[idx[b]][idx[a]] += 1
            vec[idx[a]][n + idx[b]] += 1
    norm = [math.sqrt(sum(x * x for x in v)) for v in vec]
    w = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if norm[i] and norm[j]:
                w[i][j] = w[j][i] = sum(x * y for x, y in zip(vec[i], vec[j])) / (norm[i] * norm[j])
    d = [sum(r) for r in w]
    lap = [[(1.0 if i == j and d[i] else 0.0)
            - (w[i][j] / math.sqrt(d[i] * d[j]) if w[i][j] else 0.0)
            for j in range(n)] for i in range(n)]
    return eigenvalues(lap)


def dist(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def main():
    out = {}
    sp = {}
    for l in LANGS:
        w = bible(l)
        sp[l] = [spectrum(w[0:N]), spectrum(w[30000:30000 + N])]
        out[f"same {l}"] = dist(*sp[l])
        print(l, out[f"same {l}"], file=sys.stderr, flush=True)
    for a, b in CROSS:
        out[f"T044 {a}-{b}"] = dist(sp[a][0], sp[b][0])
        out[f"T050 {a}-{b}"] = dist(sp[a][0], sp[b][1])
    for label, delete in (("logged", True), ("committed", False)):
        v = voynich(delete)
        s = {k: [spectrum(v[k][0:N]), spectrum(v[k][N:2 * N])] for k in "AB"}
        for k in "AB":
            out[f"{label} words {k}"] = len(v[k])
            out[f"{label} same {k}"] = dist(*s[k])
        ab = [dist(x, y) for x in s["A"] for y in s["B"]]
        out[f"{label} AB mean"] = sum(ab) / 4
        out[f"{label} AB min"] = min(ab)
        out[f"{label} AB max"] = max(ab)
    for t in ("T044", "T050"):
        same = max(out[f"same {l}"] for l in ("Latin", "Italian", "Finnish") )
        out[f"{t} same max 3"] = same
        out[f"{t} same max 5"] = max(out[f"same {l}"] for l in LANGS)
        out[f"{t} cross min"] = min(out[f"{t} {a}-{b}"] for a, b in CROSS)
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    print()


if __name__ == "__main__":
    main()
