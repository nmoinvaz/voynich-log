"""Recount of line-start and line-end glyph repeats on ZL3b. Usage: t1403_recount.py ZL3b OUT.json"""
import json, random, re, statistics, sys

DRAWS, SEED = 200, 1403
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|.")
MEASURES = ("first", "custos", "lastword")


def words(text):
    text = re.sub(r"<![^>]*>", "", text).replace("<%>", "").replace("<$>", "")
    text = re.sub(r"<[^>]*>", ".", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]


def load(path):
    pages = {"A": {}, "B": {}}
    lang = {}
    for row in open(path, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", row)
        if head:
            found = re.search(r"\$L=(\w)", head[2])
            lang[head[1]] = found[1] if found else None
            continue
        loc = re.match(r"<(f\w+)\.\w+,.(\w)\w*(?:;\w)?>\s+(.*)", row)
        if not loc or loc[2] != "P" or lang.get(loc[1]) not in pages:
            continue
        ws = words(loc[3])
        if ws:
            line = (GLYPH.findall(ws[0])[0], GLYPH.findall(ws[-1])[-1], GLYPH.findall(ws[-1])[0])
            pages[lang[loc[1]]].setdefault(loc[1], []).append(line)
    return pages


def shares(pages):
    hits, n = [0, 0, 0], 0
    for lines in pages:
        for a, b in zip(lines, lines[1:]):
            n += 1
            hits[0] += a[0] == b[0]
            hits[1] += a[1] == b[0]
            hits[2] += a[2] == b[0]
    return [h / n for h in hits], hits, n


def measure(pages):
    pages = list(pages.values())
    real, hits, n = shares(pages)
    rng = random.Random(SEED)
    draws = []
    for _ in range(DRAWS):
        draws.append(shares([rng.sample(p, len(p)) for p in pages])[0])
    out = {"pages": len(pages), "lines": sum(map(len, pages)), "pairs": n}
    for i, name in enumerate(MEASURES):
        col = [d[i] for d in draws]
        mean = statistics.fmean(col)
        ge = sum(x >= real[i] - 1e-12 for x in col)
        out[name] = {"hits": hits[i], "real": real[i], "shuffled": mean,
                     "sd": statistics.stdev(col), "ratio": real[i] / mean, "ge": ge,
                     "p": (1 + ge) / (DRAWS + 1)}
    return out


if __name__ == "__main__":
    result = {lang: measure(pages) for lang, pages in load(sys.argv[1]).items()}
    result["draws"] = DRAWS
    with open(sys.argv[2], "w") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")
