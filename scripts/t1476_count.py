"""T1476: recount of the T419a swap test from its report and rule text."""
import collections
import json
import random
import re
import sys

DL = sys.argv[1]
OUT = sys.argv[2]
FILES = {"ZL": "ivtff/ZL3b-n.txt", "IT": "ivtff/IT2a-n.txt"}
RARE = ["g", "x", "b", "j", "u", "z", "v", "c", "h"]
UNIT = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
DRAWS = 200
BOOT = 2000


def load(path):
    lines, lang, page = [], {}, None
    for raw in open(path, encoding="latin-1"):
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>\s*(<!(.*)>)?", raw)
        if head:
            page = head.group(1)
            found = re.search(r"\$L=(\w)", raw)
            lang[page] = found.group(1) if found else None
            continue
        m = re.match(r"<(f\w+)\.(\w+),(\S\S)(\w?)>\s*(.*)", raw)
        if not m or m.group(3)[1] != "P":
            continue
        text = m.group(5)
        first = "<%>" in text
        text = re.sub(r"<[-~]>", ".", text)
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"[{}']", "", text).lower()
        words = [tuple(UNIT.findall(w)) for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]
        lines.append({"page": m.group(1), "n": m.group(2), "first": first, "words": words})
    return lines, lang


def pct(values, q):
    return sorted(values)[int(q * len(values) + 1e-9)]


def summarize(values, q, seed):
    n = len(values)
    mean = sum(values) / n
    sd = (sum((v - mean) ** 2 for v in values) / (n - 1)) ** 0.5
    rng = random.Random(seed)
    boot = [pct(rng.choices(values, k=n), q) for _ in range(BOOT)]
    bm = sum(boot) / BOOT
    return {"mean": mean, "mean_se": sd / n ** 0.5, "pct": pct(values, q),
            "pct_se": (sum((v - bm) ** 2 for v in boot) / (BOOT - 1)) ** 0.5}


def run(name):
    lines, lang = load(DL + "/" + FILES[name])
    words = [w for l in lines for w in l["words"]]
    count = collections.Counter(words)
    units = collections.Counter(u for w in words for u in w)
    common = sorted((u for u in units if units[u] >= 200 and u not in RARE), key=lambda u: (-units[u], u))
    where = collections.defaultdict(list)
    for li, l in enumerate(lines):
        for wi, w in enumerate(l["words"]):
            for i, u in enumerate(w):
                where[u].append((li, wi, i))

    def attested(w):
        return count.get(w, 0) >= 2

    cache = {}

    def subs(w, i):
        key = (w, i)
        if key not in cache:
            cache[key] = (tuple(attested(w[:i] + (c,) + w[i + 1:]) for c in common),
                          attested(w[:i] + w[i + 1:]))
        return cache[key]

    def score(items, skip=None):
        hits = [0] * len(common)
        dele = anyn = 0
        for w, i in items:
            s, d = subs(w, i)
            for k, v in enumerate(s):
                hits[k] += v
            dele += d
            anyn += any(s)
        best = max((k for k in range(len(common)) if common[k] != skip), key=lambda k: (hits[k], -k))
        n = len(items)
        return {"S": hits[best] / n, "partner": common[best], "D": dele / n, "any": anyn / n,
                "hits": {c: hits[k] for k, c in enumerate(common)}}

    def token(t):
        li, wi, i = t
        return lines[li]["words"][wi], i

    res = {"common": common, "n_words": len(words), "glyphs": {}}
    total = sum(units.values())
    all_first = len(words) / total
    base = {"word": all_first,
            "line_first": sum(bool(l["words"]) for l in lines) / len(words),
            "para": sum(len(l["words"]) for l in lines if l["first"]) / len(words)}
    res["base"] = base
    other_name = "IT" if name == "ZL" else "ZL"
    other, _ = load(DL + "/" + FILES[other_name])
    other = {(l["page"], l["n"]): l["words"] for l in other}

    for g in RARE:
        toks = where.get(g, [])
        n = len(toks)
        if not n:
            continue
        entry = {"n": n, "words": sorted({"".join(token(t)[0]) for t in toks})}
        res["glyphs"][g] = entry
        if n < 10:
            continue
        got = score([token(t) for t in toks])
        entry.update(got)
        entry["top"] = sorted(got["hits"].items(), key=lambda kv: (-kv[1], common.index(kv[0])))[:3]
        for L in "AB":
            sel = [token(t) for t in toks if lang.get(lines[t[0]]["page"]) == L]
            entry[L] = {"n": len(sel)}
            if sel:
                s = score(sel)
                entry[L].update(S=s["S"], partner=s["partner"], D=s["D"])

        rng = random.Random("t1476 %s %s" % (name, g))
        slipS, markD, letS, letD = [], [], [], []
        named = 0
        for _ in range(DRAWS):
            unit = rng.choice(common)
            pick = rng.sample(where[unit], n)
            marked = collections.defaultdict(set)
            for li, wi, i in pick:
                marked[li, wi].add(i)
            items = []
            for li, wi, i in pick:
                w = list(lines[li]["words"][wi])
                for j in marked[li, wi]:
                    w[j] = "*"
                items.append((tuple(w), i))
            s = score(items)
            named += s["partner"] == unit
            slipS.append(s["S"])
            markD.append(sum(attested(words[k]) for k in rng.sample(range(len(words)), n)) / n)
            # position of the planted sign does not change the word left after deleting it
            unit = rng.choice(common)
            s = score([token(t) for t in rng.sample(where[unit], n)], skip=unit)
            letS.append(s["S"])
            letD.append(s["D"])
        c = {"named": named / DRAWS,
             "slip": summarize(slipS, .05, name + g + "s"),
             "mark": summarize(markD, .05, name + g + "m"),
             "letS": summarize(letS, .95, name + g + "l"),
             "letD": summarize(letD, .95, name + g + "d")}
        c["pass"] = bool(c["named"] >= .8 and c["slip"]["pct"] > c["letS"]["pct"]
                         and c["mark"]["pct"] > c["letD"]["pct"])
        entry["control"] = c
        sp, mp, ls, ld = c["slip"]["pct"], c["mark"]["pct"], c["letS"]["pct"], c["letD"]["pct"]
        if got["S"] >= sp and got["S"] > ls:
            entry["call"] = "slip"
        elif got["D"] >= mp and got["D"] > ld:
            entry["call"] = "extra mark"
        elif got["S"] <= ls and got["D"] <= ld:
            entry["call"] = "own sign"
        else:
            entry["call"] = "between"

        aligned = same = other_n = 0
        swaps = collections.Counter()
        for li, wi, i in toks:
            l = lines[li]
            o = other.get((l["page"], l["n"]))
            if o is None or len(o) != len(l["words"]):
                continue
            aligned += 1
            w, v = l["words"][wi], o[wi]
            pre, suf = w[:i], w[i + 1:]
            mid = None
            if len(v) >= len(pre) + len(suf) and v[:len(pre)] == pre and v[len(v) - len(suf):] == suf:
                mid = v[len(pre):len(v) - len(suf)]
            if mid == (g,):
                same += 1
            elif mid == ():
                swaps["(none)"] += 1
            elif mid is not None and len(mid) == 1:
                swaps[mid[0]] += 1
            else:
                other_n += 1
        entry["align"] = {"aligned": aligned, "same_n": same, "swap_n": sum(swaps.values()),
                          "swaps": sorted(swaps.items(), key=lambda kv: (-kv[1], kv[0])), "other_n": other_n}
        entry["place"] = {
            "wfirst": sum(i == 0 for _, _, i in toks) / n,
            "wlast": sum(i == len(token((li, wi, i))[0]) - 1 for li, wi, i in toks) / n,
            "lfirst": sum(wi == 0 for _, wi, _ in toks) / n,
            "llast": sum(wi == len(lines[li]["words"]) - 1 for li, wi, _ in toks) / n,
            "para": sum(lines[li]["first"] for li, _, _ in toks) / n,
        }
        entry["after_e"] = sum(i > 0 and token((li, wi, i))[0][i - 1] == "e" for li, wi, i in toks)
    return res


json.dump({k: run(k) for k in FILES}, open(OUT, "w"), indent=1, sort_keys=True)
