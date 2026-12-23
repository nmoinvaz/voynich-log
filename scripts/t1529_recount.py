"""Recount of T137: share of adjacent lines whose k-th words share the first glyph.
Usage: t1529_recount.py IVTFF_FILE OUT_JSON"""
import json, math, random, re, sys

DRAWS = 200
SEED = 1529


def load(path, braces="keep"):
    pages, lang, page = {}, {}, None
    for raw in open(path, encoding="latin-1"):
        head = re.match(r"<(f\w+)>\s*(<!.*?>)?", raw)
        if head:
            page = head.group(1)
            m = re.search(r"\$L=(\w)", head.group(2) or "")
            if m:
                lang[page] = m.group(1)
            continue
        m = re.match(r"<(f\w+)\.[^,>]+,(.)(P\w)[^>]*>\s*(.*)", raw.rstrip("\n"))
        if not m:
            continue
        page, text = m.group(1), m.group(4)
        start = "<%>" in text
        text = re.sub(r"<!.*?>", "", text)
        text = text.replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<.*?>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if braces == "delete":
            text = re.sub(r"\{[^}]*\}", "", text)
        text = text.replace("{", "").replace("}", "").replace("'", "")
        text = re.sub(r"@\d+;", "\u00a4", text)
        words = [w for w in re.split(r"[.,\s]+", text) if w]
        if words:
            pages.setdefault(page, []).append((start, words))
    return pages, lang


def first(word, composite):
    if composite:
        for g in ("cth", "ckh", "cph", "cfh", "ch", "sh"):
            if word.startswith(g):
                return g
    return word[0]


def count(lines_by_page, k, noninitial):
    pairs = same = 0
    for lines in lines_by_page:
        for a, b in zip(lines, lines[1:]):
            if noninitial and (a[0] or b[0]):
                continue
            if len(a[1]) > k and len(b[1]) > k:
                pairs += 1
                same += a[1][k] == b[1][k]
    return pairs, same


def measure(pages, lang, which, composite, noninitial):
    sel = [[(s, [first(w, composite) for w in ws]) for s, ws in pages[p]]
           for p in pages if lang.get(p) == which]
    real = [count(sel, k, noninitial) for k in range(4)]
    rng = random.Random(SEED)
    draws = [[] for _ in range(4)]
    for _ in range(DRAWS):
        shuffled = []
        for lines in sel:
            c = lines[:]
            rng.shuffle(c)
            shuffled.append(c)
        for k in range(4):
            n, s = count(shuffled, k, noninitial)
            draws[k].append(s / n)
    out = []
    for k in range(4):
        n, s = real[k]
        share = s / n
        mean = sum(draws[k]) / DRAWS
        sd = math.sqrt(sum((x - mean) ** 2 for x in draws[k]) / (DRAWS - 1))
        hits = sum(x <= share + 1e-12 for x in draws[k])
        out.append(dict(lang=which, pos=k + 1, pages=len(sel), lines=sum(map(len, sel)),
                        pairs=n, same=s, real=share, shuffled=mean, se=sd / math.sqrt(DRAWS),
                        ratio=share / mean, hits=hits, p=(1 + hits) / (DRAWS + 1)))
    return out


def main():
    path, dest = sys.argv[1], sys.argv[2]
    result = {}
    for name, braces, composite, noninitial in (
            ("primary", "keep", True, False), ("first_char", "keep", False, False),
            ("braces_deleted", "delete", True, False), ("noninitial", "keep", True, True)):
        pages, lang = load(path, braces)
        result[name] = [row for which in "AB"
                        for row in measure(pages, lang, which, composite, noninitial)]
    with open(dest, "w") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")
    for name, rows in result.items():
        print(name)
        for r in rows:
            print(f"  {r['lang']} {r['pos']} pairs={r['pairs']} real={100 * r['real']:.1f} "
                  f"shuf={100 * r['shuffled']:.1f} ratio={r['ratio']:.2f} p={r['p']:.3f}")


main()
