"""Recount of the consecutive line-opening test. Usage: t1308_recount.py OUT.json"""
import json
import os
import random
import re
import sys

ZL = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
N = 2000
PLANT_SEEDS = 20
SEED = 1308
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")


def clean(text):
    text = re.sub(r"<->|<~>", " ", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    return text.replace("{", "").replace("}", "")


def parse():
    """Return paragraphs as lists of (page, lang, opening)."""
    paras, cur, langs = [], [], {}
    page = None

    def close():
        if cur:
            paras.append(list(cur))
            cur.clear()

    with open(ZL, encoding="utf-8") as fh:
        for raw in fh:
            if raw.startswith("#"):
                continue
            head = re.match(r"<(f\w+)>\s", raw)
            if head:
                close()
                page = head.group(1)
                lang = re.search(r"\$L=(\w)", raw)
                langs[page] = lang.group(1) if lang else "-"
                continue
            m = re.match(r"<(f\w+)\.\w+,(.)(\w)\w>\s+(.*)", raw.rstrip("\n"))
            if not m or m.group(3) != "P":
                continue
            _, position, _, body = m.groups()
            if "<%>" in body or position in "@*":
                close()
            words = [w for w in re.split(r"[.,\s]+", clean(body)) if w]
            if words:
                cur.append((page, langs[page], tuple(GLYPH.findall(words[0]))))
            if "<$>" in body:
                close()
    close()
    return paras


CACHE = {}


def dist(a, b):
    key = (a, b)
    got = CACHE.get(key)
    if got is None:
        prev = list(range(len(b) + 1))
        for i, x in enumerate(a, 1):
            row = [i]
            for j, y in enumerate(b, 1):
                row.append(min(prev[j] + 1, row[j - 1] + 1, prev[j - 1] + (x != y)))
            prev = row
        got = CACHE[key] = prev[-1]
    return got


def moments(xs):
    n = len(xs)
    mean = sum(xs) / n
    var = sum((x - mean) ** 2 for x in xs) / n
    sd = var ** 0.5
    g3 = sum((x - mean) ** 3 for x in xs) / n / sd ** 3 if sd else 0.0
    g4 = sum((x - mean) ** 4 for x in xs) / n / sd ** 4 if sd else 0.0
    return mean, sd, g3, g4


def summary(obs, draws):
    mean, sd, g3, g4 = moments(draws)
    n = len(draws)
    z = (obs - mean) / sd
    oe = obs / mean
    var_z = max(0.0, 1 + z * g3 + z * z * (g4 - 1) / 4) / n
    return {"obs": obs, "E": mean, "OE": oe, "z": z,
            "se_z": var_z ** 0.5, "se_OE": oe * sd / mean / n ** 0.5}


def shuffled(ops, pools, rng):
    out = list(ops)
    for pool in pools:
        vals = [ops[i] for i in pool]
        rng.shuffle(vals)
        for i, v in zip(pool, vals):
            out[i] = v
    return out


def pools_by(keys):
    pools = {}
    for i, k in enumerate(keys):
        pools.setdefault(k, []).append(i)
    return [p for p in pools.values() if len(p) > 1]


class Text:
    def __init__(self, paras):
        self.page, self.lang, self.ops, self.first, self.pairs = [], [], [], [], []
        for para in paras:
            for k, (page, lang, op) in enumerate(para):
                if k:
                    self.pairs.append((len(self.ops) - 1, len(self.ops)))
                self.page.append(page)
                self.lang.append(lang)
                self.ops.append(op)
                self.first.append(k == 0)

    def groups(self):
        langs = [self.lang[b] for _, b in self.pairs]
        return {"A": [p for p, l in zip(self.pairs, langs) if l == "A"],
                "B": [p for p, l in zip(self.pairs, langs) if l == "B"],
                "AB": [p for p, l in zip(self.pairs, langs) if l in ("A", "B")]}

    def w_pools(self):
        return pools_by([(p, o[0], f) for p, o, f in zip(self.page, self.ops, self.first)])

    def g_pools(self):
        return pools_by(list(zip(self.page, self.first)))


def run_w(text, ops, rng):
    """D and W per group under the within-first-glyph null."""
    same = {g: [(a, b) for a, b in ps if ops[a][0] == ops[b][0]]
            for g, ps in text.groups().items()}
    pools = text.w_pools()
    draws = {g: ([], []) for g in same}
    for _ in range(N):
        s = shuffled(ops, pools, rng)
        for g in ("A", "B"):
            d = [dist(s[a], s[b]) for a, b in same[g]]
            draws[g][0].append(sum(d))
            draws[g][1].append(d.count(0))
        for k in (0, 1):
            draws["AB"][k].append(draws["A"][k][-1] + draws["B"][k][-1])
    out = {}
    for g, ps in same.items():
        if not ps:
            continue
        d = [dist(ops[a], ops[b]) for a, b in ps]
        n = len(d)
        D = summary(sum(d) / n, [x / n for x in draws[g][0]])
        out[g] = {"pairs": len(text.groups()[g]), "same": n, "D": D,
                  "W": summary(d.count(0), draws[g][1])}
    return out


def gs_counts(ops, pairs):
    g = s = 0
    for a, b in pairs:
        x, y = ops[a], ops[b]
        if x[0] == y[0] and x != y:
            g += 1
        if x != y and dist(x, y) == 1:
            s += 1
    return g, s


def run_g(text, ops, rng):
    groups = text.groups()
    pools = text.g_pools()
    draws = {g: ([], []) for g in groups}
    for _ in range(N):
        sh = shuffled(ops, pools, rng)
        for g in ("A", "B"):
            vals = gs_counts(sh, groups[g])
            for k in (0, 1):
                draws[g][k].append(vals[k])
        for k in (0, 1):
            draws["AB"][k].append(draws["A"][k][-1] + draws["B"][k][-1])
    out = {}
    for g, ps in groups.items():
        if not ps:
            continue
        obs = gs_counts(ops, ps)
        out[g] = {"G": summary(obs[0], draws[g][0]), "S": summary(obs[1], draws[g][1])}
    return out


def plant(text, share, rng):
    ops = list(text.ops)
    donors = {}
    for i, (p, o, f) in enumerate(zip(text.page, ops, text.first)):
        donors.setdefault((p, o[0], f), []).append(i)

    def close(a, b):
        return ops[a][0] == ops[b][0] and dist(ops[a], ops[b]) <= 2

    eligible = [p for p in text.groups()["AB"] if close(*p)]
    rng.shuffle(eligible)
    swaps = 0
    for a, b in eligible[:round(len(eligible) * share)]:
        if not close(a, b):
            continue
        key = (text.page[b], ops[b][0], text.first[b])
        cands = [j for j in donors[key] if j not in (a, b) and dist(ops[a], ops[j]) >= 3]
        if cands:
            j = rng.choice(cands)
            ops[b], ops[j] = ops[j], ops[b]
            swaps += 1
    return ops, len(eligible), swaps


def mean_sd(xs):
    mean, sd, _, _ = moments(xs)
    return {"mean": mean, "sd": sd}


def run_plant(text, share):
    rows = []
    for seed in range(PLANT_SEEDS):
        rng = random.Random(SEED * 1000 + seed + int(share * 100) * 100)
        ops, eligible, swaps = plant(text, share, rng)
        w = run_w(text, ops, rng)["AB"]
        row = {"eligible": eligible, "swaps": swaps, "pairs": w["pairs"], "same": w["same"]}
        for name in ("D", "W"):
            for k in ("obs", "OE", "z", "se_z", "se_OE"):
                row[f"{name}_{k}"] = w[name][k]
        if seed < 5:
            g = run_g(text, ops, rng)["AB"]
            for name in ("G", "S"):
                for k in ("obs", "OE", "z", "se_z", "se_OE"):
                    row[f"{name}_{k}"] = g[name][k]
        rows.append(row)
    return {k: mean_sd([r[k] for r in rows if k in r]) for k in rows[0]}


def main():
    text = Text(parse())
    rng = random.Random(SEED)
    out = run_w(text, text.ops, rng)
    for g, v in run_g(text, text.ops, rng).items():
        out[g].update(v)
    out["plant50"] = run_plant(text, 0.5)
    out["plant100"] = run_plant(text, 1.0)
    with open(sys.argv[1], "w") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()
