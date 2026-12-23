import json, math, random, re, sys
from functools import lru_cache
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff"
ROOT = Path(__file__).resolve().parents[1]
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
SEED, DRAWS, BOOTS = 1316, 100, 500


# False is the blind first-pass reading, True the convention in the reviewed code.
NAMES = ("letters_only", "glyph_units", "at_opens", "tilde_joins", "run_on", "no_rosettes",
         "rank_bounds")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def words(text, opt):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<->" if opt["tilde_joins"] else r"<[-~]>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m[1])), text)
    text = re.sub(r"[{}\s]", "", text)
    out = [w for w in re.split(r"[.,]", text) if w]
    if opt["letters_only"]:
        out = [w for w in out if re.fullmatch(r"[a-z]+", w)]
    if opt["glyph_units"]:
        out = [tuple(GLYPH.findall(w)) if re.fullmatch(r"[a-z]+", w) else tuple(w) for w in out]
    return out


def paragraphs(path, group, opt):
    """Paragraphs of at least two lines, built from the lines whose page language is in group."""
    out, lang, cur = [], {}, []
    page, inside = None, False

    def close():
        nonlocal cur
        if len(cur) >= 2:
            out.append(cur)
        cur = []

    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<(f\w+)>\s", raw)
        if head:
            page = head[1]
            m = re.search(r"\$L=(\w)", raw)
            lang[page] = m[1] if m else None
            if opt["no_rosettes"] and not re.fullmatch(r"f\d+[rv]\d?", page):
                lang[page] = None
            if not opt["run_on"]:
                close()
                inside = False
            continue
        m = re.match(r"<f\w+\.\w+,(.)(\w)\w*(?:;\w)?>\s+(.*)", raw)
        if not m or m[2] != "P" or lang.get(page) not in ("A", "B") or lang[page] not in group:
            continue
        text = m[3]
        ws = words(text, opt)
        if opt["run_on"] and not ws:
            continue
        opens = "<%>" in text or (opt["at_opens"] and m[1] == "@")
        if opens:
            close()
        if not opt["run_on"]:
            inside = inside or opens
            if not inside:
                continue
        cur.append(ws)
        if "<$>" in text:
            close()
            inside = False
    close()
    return out


@lru_cache(maxsize=None)
def similar(a, b):
    if "?" in a or "?" in b:
        return False
    if a == b:
        return True
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        return a[i + 1:] == b[i + 1:]
    return a[i:] == b[i + 1:]


def pairs(lines):
    """Slot list of inner words, and index pairs for same line and one break."""
    slots, pos = [], 0
    for li, line in enumerate(lines):
        for wi, w in enumerate(line):
            if 0 < wi < len(line) - 1:
                slots.append((pos, li, wi, w))
            pos += 1
    same, across = [], []
    for i, a in enumerate(slots):
        for j in range(i + 1, len(slots)):
            b = slots[j]
            d = b[0] - a[0]
            if d > 6:
                break
            if d >= 3:
                if b[1] == a[1]:
                    same.append((i, j))
                elif b[1] == a[1] + 1:
                    across.append((i, j))
    return slots, same, across


def stats(par, rng):
    slots, same, across = pairs(par)
    base = [s[3] for s in slots]
    groups = {}
    for i, s in enumerate(slots):
        groups.setdefault(s[2], []).append(i)

    def count(ws):
        return (sum(similar(ws[i], ws[j]) for i, j in same),
                sum(similar(ws[i], ws[j]) for i, j in across))

    obs = count(base)
    draws = []
    for _ in range(DRAWS):
        ws = base[:]
        for g in groups.values():
            vals = [base[i] for i in g]
            rng.shuffle(vals)
            for i, v in zip(g, vals):
                ws[i] = v
        draws.append(count(ws))
    return obs, draws, (len(same), len(across))


def quantile(xs, q):
    k = q * (len(xs) - 1)
    f = int(k)
    c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def mean(xs):
    return sum(xs) / len(xs)


def cov(x, y):
    mx, my = mean(x), mean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (len(x) - 1)


def row(stat, rng, opt):
    obs = [sum(s[0][c] for s in stat) for c in (0, 1)]
    totals = [[sum(s[1][k][c] for s in stat) for k in range(DRAWS)] for c in (0, 1)]
    exp = [mean(t) for t in totals]
    ratio = [obs[c] / exp[c] for c in (0, 1)]
    D = math.log(ratio[0]) - math.log(ratio[1])
    cv = [cov(totals[c], totals[c]) / exp[c] ** 2 for c in (0, 1)]
    cross = cov(totals[0], totals[1]) / (exp[0] * exp[1])
    se_D = math.sqrt((cv[0] + cv[1] - 2 * cross) / DRAWS)
    items = [(s[0][0], mean([d[0] for d in s[1]]), s[0][1], mean([d[1] for d in s[1]])) for s in stat]
    boots = []
    for _ in range(BOOTS):
        a, b, c, d = map(sum, zip(*rng.choices(items, k=len(items))))
        boots.append(math.log(a / b) - math.log(c / d))
    res = {"paragraphs": len(stat), "pairs_same": sum(s[2][0] for s in stat),
           "pairs_across": sum(s[2][1] for s in stat), "obs_same": obs[0], "obs_across": obs[1],
           "exp_same": exp[0], "exp_across": exp[1], "same": ratio[0], "across": ratio[1], "D": D,
           "se_same": ratio[0] * math.sqrt(cv[0] / DRAWS), "se_across": ratio[1] * math.sqrt(cv[1] / DRAWS),
           "se_D": se_D}
    again = [sorted(rng.choices(boots, k=BOOTS)) for _ in range(1000)]
    boots.sort()
    for name, q in (("lo", 0.025), ("hi", 0.975)):
        qs = [quantile(s, q) for s in again]
        res[name] = quantile(boots, q)
        if opt["rank_bounds"]:
            res[name] = boots[int(q * BOOTS) - (name == "hi")]
        res["se_" + name] = math.sqrt(cov(qs, qs) + se_D ** 2)
    return res


def run(opt, tags=("ZL", "IT"), groups=("A+B", "A", "B")):
    out = {}
    for tag in tags:
        for group in groups:
            rng = random.Random(f"{SEED}-{tag}-{group}")
            stat = [stats(p, rng) for p in paragraphs(DATA / FILES[tag], group, opt)]
            out[f"{tag} {group}"] = row(stat, rng, opt)
    return out


if __name__ == "__main__":
    opt = dict.fromkeys(NAMES, "--reviewed" in sys.argv)
    json.dump(run(opt), sys.stdout, indent=1, sort_keys=True)
    print()
