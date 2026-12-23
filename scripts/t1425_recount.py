"""Share of word-length entropy explained by last-vs-middle position, ZL3b A and B."""
import argparse, collections, math, re

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@|[a-z]")


def lines(path, braces="keep"):
    lang = None
    for raw in open(path, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            m = re.search(r"\$L=(\w)", head.group(2))
            lang = m.group(1) if m else None
            continue
        loc = re.match(r"<f\w+\.\w+,.(\w)\w*>\s+(.*)", raw)
        if not loc or loc.group(1) != "P" or lang not in ("A", "B"):
            continue
        t = re.sub(r"<![^>]*>|<%>|<\$>", "", loc.group(2).strip())
        t = re.sub(r"<[^>]*>", ".", t)
        t = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"\{[^}]*\}", "", t) if braces == "delete" else re.sub(r"[{}]", "", t)
        t = re.sub(r"@\d+;", "@", t)
        words = [re.sub(r"[^a-z@?]", "", w.lower()) for w in re.split(r"[.,]", t)]
        yield lang, [w for w in words if w]


def entropy(counts):
    n = sum(counts)
    return -sum(c / n * math.log2(c / n) for c in counts if c)


def measure(rows, length):
    tab = [collections.Counter(), collections.Counter()]
    used = 0
    for words in rows:
        if len(words) < 3:
            continue
        used += 1
        for i, w in enumerate(words[1:], 1):
            if "?" not in w:
                tab[i == len(words) - 1][length(w)] += 1
    both = tab[0] + tab[1]
    n = sum(both.values())
    h = entropy(both.values())
    cond = sum(sum(t.values()) / n * entropy(t.values()) for t in tab)
    return used, sum(tab[0].values()), sum(tab[1].values()), h, h - cond, 100 * (h - cond) / h


UNITS = {"glyph": lambda w: len(GLYPH.findall(w)), "eva": len}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    a = ap.parse_args()
    print("braces,unit,lang,lines,middle,last,H_bits,MI_bits,share_pct")
    for braces in ("keep", "delete"):
        data = list(lines(a.ivtff, braces))
        for unit, length in UNITS.items():
            for lang in "AB":
                u, m, l, h, mi, s = measure([w for g, w in data if g == lang], length)
                print(f"{braces},{unit},{lang},{u},{m},{l},{h:.6f},{mi:.6f},{s:.4f}")
