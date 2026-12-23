"""T1453: recount of T413d. Usage: t1453_recount.py DL OUT.json"""
import json, math, random, re, sys
from statistics import mean, pstdev

DRAWS = 5000
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
PF = {"p", "f", "cph", "cfh"}


def words_of(text, loader):
    text = re.sub(r"\{[^}]*\}", "", text) if loader == "logged" else text.replace("{", "").replace("}", "")
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    return [w for w in (re.sub(r"[^a-z]", "", t.lower()) for t in re.split(r"[.,\s]+", text)) if w]


def load(path, loader):
    """Pages in file order: (name, language, paragraphs), a paragraph being a list of word lists."""
    pages, open_par = [], None
    for raw in open(path, encoding="latin-1"):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            lang = re.search(r"\$L=(\w)", head[2])
            pages.append((head[1], lang[1] if lang else None, []))
            open_par = None
            continue
        line = re.match(r"<f\w+\.\w+,.(\w)\w?[^>]*>\s+(.*)", raw)
        if not line or line[1] != "P":
            continue
        text = line[2]
        if "<%>" in text:
            open_par = []
            pages[-1][2].append(open_par)
        if open_par is not None:
            words = words_of(text, loader)
            if words:
                open_par.append(words)
        if "<$>" in text:
            open_par = None
    return pages


def counts(words):
    units = [u for w in words for u in UNIT.findall(w)]
    return (sum(u in PF for u in units), len(units)), (len(units), len(words))


def select(pages, lang):
    out = []
    for name, l, paragraphs in pages:
        kept = [p for p in paragraphs if len(p) >= 2]
        if l == lang and len(kept) >= 2:
            out.append((name, kept))
    return out


def levels(groups, m):
    """groups: per page, list of word lists."""
    cs = [[counts(line)[m] for line in page] for page in groups]
    flat = [c for page in cs for c in page]
    return {"pooled": sum(a for a, _ in flat) / sum(b for _, b in flat),
            "line_mean": mean(a / b for a, b in flat),
            "page_mean": mean(mean(a / b for a, b in page) for page in cs)}


def measure(sel, seed):
    res = {"pages": len(sel)}
    for m, key in enumerate(("m1", "m2")):
        values = [[counts(p[0])[m][0] / counts(p[0])[m][1] for p in kept] for _, kept in sel]
        d_of = lambda picks: mean(v[i] - (sum(v) - v[i]) / (len(v) - 1) for v, i in zip(values, picks))
        obs = d_of([0] * len(values))
        rng = random.Random(seed + m)
        null = [d_of([rng.randrange(len(v)) for v in values]) for _ in range(DRAWS)]
        hi = sum(x >= obs - 1e-12 for x in null)
        lo = sum(x <= obs + 1e-12 for x in null)
        res[key] = {
            "head": levels([[kept[0][0]] for _, kept in sel], m),
            "later": levels([[p[0] for p in kept[1:]] for _, kept in sel], m),
            "body": levels([[l for p in kept for l in p[1:]] for _, kept in sel], m),
            "D": obs, "null_mean": mean(null), "null_sd": pstdev(null),
            "hits_up": hi, "hits_lo": lo, "p_up": (1 + hi) / (DRAWS + 1), "p_lo": (1 + lo) / (DRAWS + 1),
        }
    return res


def latin_words(path):
    text = open(path, encoding="utf-8").read()
    verses = re.findall(r"<seg[^>]*type=.verse.[^>]*>(.*?)</seg>", text, re.S)
    return [w for v in verses for w in re.findall(r"[a-z]+", v.lower())]


def pour(pages, words):
    it = iter(words)
    return [(n, l, [[[next(it) for _ in line] for line in p] for p in ps]) for n, l, ps in pages]


def plant(sel, longs, rng):
    out = []
    for name, kept in sel:
        first = list(kept[0][0])
        for i in rng.sample(range(len(first)), max(1, round(0.25 * len(first)))):
            first[i] = rng.choice(longs)
        out.append((name, [[first] + kept[0][1:]] + kept[1:]))
    return out


def main(dl, out):
    latin = latin_words(f"{dl}/bible/Latin.xml")
    longs = [w for w in latin if len(w) >= 9]
    result = {}
    for loader in ("logged", "kept"):
        res = result[loader] = {}
        zl = load(f"{dl}/ivtff/ZL3b-n.txt", loader)
        it = load(f"{dl}/ivtff/IT2a-n.txt", loader)
        poured = pour(zl, latin)
        for lang in "AB":
            res[f"latin_{lang}"] = measure(select(poured, lang), 1453)
            res[f"planted_{lang}"] = measure(plant(select(poured, lang), longs, random.Random(1453)), 1453)
            for name, pages in (("zl", zl), ("it", it)):
                sel = select(pages, lang)
                r = res[f"{name}_{lang}"] = measure(sel, 1453)
                tails = [(kept[0][0][1:], [p[0][1:] for p in kept[1:]]) for _, kept in sel]
                r["after_first_word"] = {"head": levels([[h] for h, _ in tails if h], 0),
                                         "later": levels([[l for l in ls if l] for _, ls in tails if any(ls)], 0)}
                has_pf = lambda line: counts(line[:1])[0][0] > 0
                r["opens_pf"] = {"head": mean(has_pf(k[0][0]) for _, k in sel),
                                 "later": mean(has_pf(p[0]) for _, k in sel for p in k[1:])}
    json.dump(result, open(out, "w"), indent=1, sort_keys=True)
    for loader, res in result.items():
        for key, r in res.items():
            for m in ("m1", "m2"):
                x = r[m]
                lv = " / ".join(f"{x[g]['pooled']:.3f}" for g in ("head", "later", "body"))
                print(f"{loader:6} {key:10} {r['pages']} {m} {lv}  D {x['D']:+.3f} ({x['null_mean']:+.3f}) "
                      f"p {x['p_up']:.4f}/{x['p_lo']:.4f}")


main(*sys.argv[1:])
