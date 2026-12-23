"""Recount of T183: JS of herbal A page pairs against folio distance."""
import argparse, collections, csv, hashlib, math, os, random, re

HEADER = re.compile(r"^<(f\w+)>\s+<!(.*)>")
LOCUS = re.compile(r"^<(f\w+)\.[^>]*>\s+(.*)$")


def words(text, braces):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"\{[^}]*\}", "", text) if braces == "delete" else re.sub(r"[{}]", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]


def pages(path, braces):
    order, meta, text = [], {}, collections.defaultdict(list)
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            if m := HEADER.match(line):
                order.append(m[1])
                meta[m[1]] = dict(re.findall(r"\$(\w)=(\S)", m[2]))
            elif m := LOCUS.match(line):
                text[m[1]] += words(m[2], braces)
    return [(p, text[p]) for p in order
            if meta[p].get("I") == "H" and meta[p].get("L") == "A" and len(text[p]) >= 80]


def js(a, b):
    na, nb = sum(a.values()), sum(b.values())
    total = 0.0
    for w in sorted(set(a) | set(b)):
        p, q = a[w] / na, b[w] / nb
        m = (p + q) / 2
        if p:
            total += p * math.log2(p / m) / 2
        if q:
            total += q * math.log2(q / m) / 2
    return total


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = (i + j) / 2 + 1
        i = j + 1
    return out


def centred(values):
    r = ranks(values)
    mean = sum(r) / len(r)
    r = [x - mean for x in r]
    norm = math.sqrt(sum(x * x for x in r))
    return [x / norm for x in r]


def count(path, braces, distance, draws, seed):
    kept = pages(path, braces)
    n = len(kept)
    counts = [collections.Counter(w) for _, w in kept]
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    x = centred([js(counts[i], counts[j]) for i, j in pairs])
    if distance == "folio":
        pos = [int(re.match(r"f(\d+)", p)[1]) for p, _ in kept]
    else:
        pos = list(range(n))

    def rho(place):
        y = centred([abs(place[i] - place[j]) for i, j in pairs])
        return math.fsum(a * b for a, b in zip(x, y))

    observed = rho(pos)
    rng = random.Random(seed)
    shuffled = list(pos)
    null = []
    for _ in range(draws):
        rng.shuffle(shuffled)
        null.append(rho(shuffled))
    hits = sum(v >= observed - 1e-12 for v in null)
    return dict(braces=braces, distance=distance, seed=seed, draws=draws, pages=n,
                words=sum(len(w) for _, w in kept), pairs=len(pairs), rho=f"{observed:.6f}",
                hits=hits, p=f"{(hits + 1) / (draws + 1):.6f}",
                null_max=f"{max(null):.6f}"), [(p, len(w)) for p, w in kept]


def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    ap.add_argument("out")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    with open(a.ivtff, "rb") as f:
        print("sha256", hashlib.sha256(f.read()).hexdigest())
    row, kept = count(a.ivtff, "keep", "folio", 200, 1406)
    write(os.path.join(a.out, "blind.csv"), [row])
    write(os.path.join(a.out, "blind_pages.csv"), [dict(page=p, words=c) for p, c in kept])
    print(row)
