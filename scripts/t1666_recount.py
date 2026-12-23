"""Recount of T1659 from the plans' text: loader, twins, fit, page bootstrap, planted arms.

usage: t1666_recount.py <dl> <table.json> <outdir>
"""
import csv, json, math, random, re, statistics, sys
from collections import Counter

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
PAIRS = ("ch/sh", "o/qo", "t/k")
VARS = ("r", "c", "g")
B = 1000


def render(text, table):
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\s", "", text)
    text = re.sub(r"@\d+;", "\0", text)
    if table:
        text = "".join(ch if ch in ".," else table.get(ch, "?") for ch in text)
    text = text.replace("\0", "?").replace("'", "")
    return [w for w in re.split(r"[.,]", text) if w]


def load(path, table):
    """pages in file order: {name, lang, paras: [[(locator, words), ...], ...]}"""
    pages, page, para = [], None, None
    for line in open(path, encoding="utf-8", errors="replace"):
        if line.startswith("#"):
            continue
        head = re.match(r"<(f[^.>,]+)>\s*(.*)", line)
        if head:
            lang = re.search(r"\$L=(\w)", head.group(2))
            page = {"name": head.group(1), "lang": lang.group(1) if lang else "", "paras": []}
            pages.append(page)
            para = None
            continue
        m = re.match(r"<(f[^.>,]+)\.[^,>]+,(.)(\w)\w*>\s*(.*)", line)
        if not m or m.group(3) != "P":
            continue
        assert m.group(1) == page["name"]
        body = m.group(4)
        if "<%>" in body:
            para = []
        if para is None:
            continue
        para.append((m.group(2), render(body, table)))
        if "<$>" in body:
            page["paras"].append(para)
            para = None
    return pages


def kept(word):
    return "?" not in word and "!" not in word


def walk(page):
    """mid-line tokens of one page: (word, r, c, g, first_line)"""
    glyphs = [[[len(GLYPH.findall(w)) for w in words] for _, words in p] for p in page["paras"]]
    page_total = sum(n for p in glyphs for line in p for n in line)
    before_page = 0
    for p, para in enumerate(page["paras"]):
        total = sum(n for line in glyphs[p] for n in line)
        before = 0
        for i, (loc, words) in enumerate(para):
            keep = [j for j, w in enumerate(words) if kept(w)]
            if len(para) >= 3 and loc in "@+" and len(keep) >= 4:
                for index in range(1, len(keep) - 1):
                    j = keep[index]
                    off = before + sum(glyphs[p][i][:j])
                    yield (words[j], index / (len(keep) - 1), off / total,
                           (before_page + off) / page_total, i == 0)
            before += sum(glyphs[p][i])
        before_page += total


def enters(page):
    return sum(len(p) >= 3 for p in page["paras"]) >= 2


def twins(pages):
    count = Counter(t[0] for page in pages for t in walk(page))
    out = []
    for a in sorted(count):
        if count[a] < 30:
            continue
        cands = []
        if a.startswith("ch"):
            cands.append(("ch/sh", "sh" + a[2:]))
        if a.startswith("o"):
            cands.append(("o/qo", "q" + a))
        if a.count("t") == 1:
            cands.append(("t/k", a.replace("t", "k")))
        out += [(pair, a, b) for pair, b in cands if count[b] >= 30]
    return out


def rows_of(pages, tw):
    """one list of rows per entering page: [twin, pair, a, r, c, g, first_line]"""
    where = {}
    for i, (pair, a, b) in enumerate(tw):
        k = PAIRS.index(pair)
        where.setdefault(a, []).append((i, k, 1))
        where.setdefault(b, []).append((i, k, 0))
    out = []
    for page in pages:
        if not enters(page):
            continue
        rows = [[i, k, a, r, c, g, first]
                for word, r, c, g, first in walk(page) for i, k, a in where.get(word, ())]
        out.append((page["lang"], rows))
    return out


def stats(rows):
    tw, pr = {}, {}
    for i, k, a, r, c, g, _ in rows:
        t = tw.get(i)
        if t is None:
            t = tw[i] = [0] * 8
        t[0] += 1
        t[1] += a
        t[2] += r
        t[3] += c
        t[4] += g
        if a:
            t[5] += r
            t[6] += c
            t[7] += g
        s = pr.get(k)
        if s is None:
            s = pr[k] = [0] * 10
        for n, v in enumerate((1, r, c, g, r * r, r * c, r * g, c * c, c * g, g * g)):
            s[n] += v
    return list(tw.items()), list(pr.items())


def solve(parts, weights):
    tw, pr = {}, {}
    for p, w in weights:
        for src, dst, size in ((parts[p][0], tw, 8), (parts[p][1], pr, 10)):
            for key, v in src:
                acc = dst.get(key)
                if acc is None:
                    dst[key] = [w * x for x in v]
                else:
                    for n in range(size):
                        acc[n] += w * v[n]
    m = [[0.0] * 4 for _ in range(3)]
    for key in sorted(pr):
        n, r, c, g, rr, rc, rg, cc, cg, gg = pr[key]
        mean = (r / n, c / n, g / n)
        raw = ((rr, rc, rg), (rc, cc, cg), (rg, cg, gg))
        tot = (r, c, g)
        for i in range(3):
            for j in range(3):
                m[i][j] += raw[i][j] - tot[i] * mean[j]
    for key in sorted(tw):
        n, a, r, c, g, ar, ac, ag = tw[key]
        for i, (x, ax) in enumerate(((r, ar), (c, ac), (g, ag))):
            m[i][3] += ax - a * x / n
    for i in range(3):
        for j in range(i + 1, 3):
            f = m[j][i] / m[i][i]
            m[j] = [x - f * y for x, y in zip(m[j], m[i])]
    beta = [0.0] * 3
    for i in (2, 1, 0):
        beta[i] = (m[i][3] - sum(m[i][j] * beta[j] for j in range(i + 1, 3))) / m[i][i]
    return beta


def fit(groups):
    """groups: one row list per page"""
    parts = [stats(rows) for rows in groups if rows]
    n = len(parts)
    point = solve(parts, [(p, 1) for p in range(n)])
    rng = random.Random(1647)
    draws = [[], [], []]
    for _ in range(B):
        weights = sorted(Counter(rng.choices(range(n), k=n)).items())
        for i, v in enumerate(solve(parts, weights)):
            draws[i].append(v)
    out = {"rows": sum(len(g) for g in groups), "pages": n}
    for i, name in enumerate(VARS):
        s = sorted(draws[i])
        out[name] = {"b": point[i], "lo": s[24], "hi": s[-25], "sd": statistics.stdev(s)}
    return out


def copy_pages(pages, seed):
    rng = random.Random(seed)
    out = []
    for page in pages:
        if not enters(page):
            continue
        paras = []
        for para in page["paras"]:
            lines = []
            for loc, words in para:
                slots = [j for j, w in enumerate(words) if kept(w)][1:-1]
                moved = [words[j] for j in slots]
                rng.shuffle(moved)
                new = list(words)
                for j, w in zip(slots, moved):
                    new[j] = w
                lines.append((loc, new))
            rng.shuffle(lines)
            paras.append(lines)
        out.append(dict(page, paras=paras))
    prng = random.Random(seed + ":paragraphs")
    for page in out:
        prng.shuffle(page["paras"])
    return out


def plant(groups, column, size, seed):
    agg = {}
    for _, rows in groups:
        for row in rows:
            t = agg.setdefault(row[0], [0, 0, 0.0])
            t[0] += 1
            t[1] += row[2]
            t[2] += row[column]
    rng = random.Random(seed)
    for _, rows in groups:
        for row in rows:
            n, a, x = agg[row[0]]
            d = size * (row[column] - x / n)
            u = rng.random()
            if row[2] == 0 and d > 0 and u < d / (1 - a / n):
                row[2] = 1
            elif row[2] == 1 and d < 0 and u < -d / (a / n):
                row[2] = 0


def arm(pages, tw, task, name, column, size):
    out = []
    for k in range(20):
        seed = f"{task}:{name}:{k}"
        groups = rows_of(copy_pages(pages, seed), tw)
        if column is not None:
            plant(groups, column, size, seed + ":plant")
        out.append(fit([rows for _, rows in groups]))
        print(task, name, k, flush=True)
    return out


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def power(se):
    return phi(0.07 / se - 1.96) + phi(-0.07 / se - 1.96)


def excludes(s):
    return s["lo"] > 0 or s["hi"] < 0


def main(dl, table_path, out):
    table = json.load(open(table_path))["GC"]
    res = {}
    for label, file, tab in (("GC2a", "GC2a-n.txt", table), ("IT2a", "IT2a-n.txt", None)):
        pages = load(f"{dl}/ivtff/{file}", tab)
        tw = twins(pages)
        groups = rows_of(pages, tw)
        both = Counter()
        seen = {}
        for _, rows in groups:
            for row in rows:
                seen.setdefault(row[0], set()).add(row[2])
        for i, (pair, _, _) in enumerate(tw):
            both[pair] += len(seen.get(i, ())) == 2
        info = {
            "pages_entering": len(groups),
            "t1642_rows": sum((t[0] == a) + (t[0] == b) for page in pages for t in walk(page)
                              for _, a, b in tw),
            "twins": {p: sum(q == p for q, _, _ in tw) for p in PAIRS},
            "both_forms": {p: both[p] for p in PAIRS},
            "twin_list": tw,
        }
        parts = {"all": [r for _, r in groups],
                 "nofirst": [[x for x in r if not x[6]] for _, r in groups],
                 "A": [r for lang, r in groups if lang == "A"],
                 "B": [r for lang, r in groups if lang == "B"]}
        for k, pair in enumerate(PAIRS):
            parts[pair] = [[x for x in r if x[1] == k] for _, r in groups]
            parts[pair + " nofirst"] = [[x for x in r if x[1] == k and not x[6]] for _, r in groups]
        info["fits"] = {name: fit(g) for name, g in parts.items()}
        res[label] = info
        print(label, "scored", flush=True)
        if label == "GC2a":
            gc_pages, gc_tw = pages, tw
    arms = {}
    for task, size in (("1647", 0.055), ("1659", 0.07)):
        names = [("planted_c", 4), ("planted_g", 5)] + ([("null", None)] if task == "1659" else [])
        for name, column in names:
            arms[f"{task}:{name}"] = arm(gc_pages, gc_tw, task, name, column, size)
    res["arms"] = arms
    summ = {}
    for key, copies in arms.items():
        s = summ[key] = {}
        for v in ("c", "g"):
            ses = [(x[v]["hi"] - x[v]["lo"]) / 2 / 1.96 for x in copies]
            s[v] = {"mean_b": statistics.mean(x[v]["b"] for x in copies),
                    "excl": sum(excludes(x[v]) for x in copies),
                    "se": statistics.mean(ses), "se_sd": statistics.stdev(ses),
                    "se_max": max(ses)}
    res["arm_summary"] = summ
    res["power"] = {}
    for name, v in (("planted_c", "c"), ("planted_g", "g")):
        s = summ[f"1647:{name}"][v]
        res["power"][name] = {"se": s["se"], "power": power(s["se"]),
                              "se_of_mean": s["se_sd"] / math.sqrt(20), "power_widest": power(s["se_max"])}
    with open(f"{out}/own.json", "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
