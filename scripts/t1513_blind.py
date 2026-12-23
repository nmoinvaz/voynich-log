"""T1513 blind pass. Usage: t1513_blind.py DL TIMM"""
import heapq, math, re, sys
from collections import Counter

DL, TIMM = sys.argv[1], sys.argv[2]
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")

def voynich(keep_braces):
    out = {"A": [], "B": []}
    lang = None
    for line in open(DL + "/ivtff/ZL3b-n.txt", encoding="utf-8", errors="replace"):
        head = re.match(r"<f[0-9a-zRV]+>\s+<!(.*)>", line)
        if head:
            m = re.search(r"\$L=(\w)", head.group(1))
            lang = m.group(1) if m else None
            continue
        m = re.match(r"<f[^>]*\.\d+[^>]*>\s+(.*)", line)
        if not m or lang not in out:
            continue
        t = re.sub(r"<![^>]*>", "", m.group(1))
        t = re.sub(r"<->|<~>", ".", t)
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", t)
        out[lang] += [w.lower() for w in re.split(r"[.,\s]+", t) if re.fullmatch("[A-Za-z]+", w)]
    return out

def latin():
    text = open(DL + "/bible/Latin.xml", encoding="utf-8").read()
    return [w for seg in re.findall(r"<seg[^>]*>(.*?)</seg>", text, re.S)
            for w in re.findall(r"[^\W\d_]+", seg.lower())]

def huffman(words, k=20):
    freq = Counter(words)
    heap = [(n, i, w) for i, (w, n) in enumerate(freq.items())]
    order = len(heap)
    while (len(heap) - 1) % (k - 1):
        heap.append((0, order, None)); order += 1
    heapq.heapify(heap)
    while len(heap) > 1:
        kids = [heapq.heappop(heap) for _ in range(k)]
        heapq.heappush(heap, (sum(c[0] for c in kids), order, kids)); order += 1
    code, stack = {}, [(heap[0], "")]
    while stack:
        (_, _, node), pre = stack.pop()
        if isinstance(node, list):
            stack += [(c, pre + "abcdefghijklmnopqrst"[i]) for i, c in enumerate(node)]
        elif node is not None:
            code[node] = pre
    return code

def ranks(v):
    order = sorted(range(len(v)), key=v.__getitem__)
    r, i = [0.0] * len(v), 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for q in range(i, j + 1):
            r[order[q]] = (i + j) / 2 + 1
        i = j + 1
    return r

def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    return (sum((x - ma) * (y - mb) for x, y in zip(a, b))
            / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)))

def measure(name, tokens, units):
    count = Counter(tokens)
    kept = {tuple(units(w)): n for w, n in count.items() if n >= 3}
    types = list(kept)
    prefixes = {t[:i] for t in types for i in range(1, len(t))}
    p1 = sum(t in prefixes for t in types) / len(types)
    begins = sum(any(t[:i] in kept for i in range(1, len(t))) for t in types) / len(types)
    rho = pearson(ranks([len(t) for t in types]), ranks([math.log(kept[t]) for t in types]))
    total = sum(kept.values())
    h = -sum(n / total * math.log2(n / total) for n in kept.values())
    mean = sum(len(t) * n for t, n in kept.items()) / total
    k = len({u for t in types for u in t})
    print(f"{name},{len(tokens)},{len(types)},{100*p1:.1f},{100*begins:.1f},{rho:.2f},"
          f"{h/(mean*math.log2(k)):.2f},{k}")

if __name__ == "__main__":
    bible = latin()
    code = huffman(bible)
    timm = [w for l in open(TIMM, encoding="utf-8") if not l.startswith("#") for w in l.split()]
    print("text,tokens,types,p1_prefix_of,p1_begins_with,rho,efficiency,alphabet")
    for loader, keep in (("kept", True), ("deleted", False)):
        for lang, words in voynich(keep).items():
            n = len(words)
            measure(f"Voynich {lang} braces {loader}", words, UNIT.findall)
            if keep:
                measure(f"Latin {lang}", bible[:n], list)
                measure(f"Timm {lang}", timm[:n], UNIT.findall)
                measure(f"Huffman {lang}", [code[w] for w in bible[:n]], list)
