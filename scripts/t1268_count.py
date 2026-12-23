"""Recount of T558 from its plan and report. Usage: python3 t1268_count.py OUT.json"""
import json, math, os, random, re, sys
from collections import Counter

IVTFF = os.path.expanduser("~/Source/voynich-log/dl/ivtff")
DRAWS = 10000
BOOT = 200
SLOTS = ["qsd", "oy", "lr", "kptf", "SC", "KPTF", "eEB", "sd", "oa", "iJU", "dlrmn", "y"]
PUSH = [("y", 1, 11), ("d", 0, 10), ("d", 7, 10), ("r", 2, 10), ("l", 2, 10),
        ("o", 1, 8), ("d", 0, 7), ("s", 0, 7)]
REGULAR_CHARS = set("oeEBCSyadiJUkKlrstTnqpPmfF")
REPL = [("ckh", "K"), ("cfh", "F"), ("cth", "T"), ("cph", "P"), ("ch", "C"), ("sh", "S"),
        ("eee", "B"), ("ee", "E"), ("iii", "U"), ("ii", "J")]


def read(name, join_commas=False):
    """Return {section: [slot word or None for unreadable]} from paragraph loci."""
    out = {"A": [], "B": []}
    section = None
    with open(os.path.join(IVTFF, name), encoding="latin-1") as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            head = re.match(r"<(f\w+)>\s", line)
            if head:
                lang = re.search(r"\$L=(\w)", line)
                section = lang.group(1) if lang else None
                continue
            m = re.match(r"<f\w+\.\w+,[@+*=&~/!]P\w>\s+(.*)", line.rstrip())
            if not m or section not in out:
                continue
            text = m.group(1)
            if join_commas:
                text = text.replace(",", "")
            text = re.sub(r"<![^>]*>", "", text)
            text = text.replace("<->", ".").replace("<~>", ".")
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
            text = text.replace("{", "").replace("}", "")
            text = re.sub(r"@\d+;", "?", text).lower()
            for tok in re.split(r"[.,\s]+", text):
                if tok:
                    out[section].append(to_slot(tok))
    return out


def to_slot(tok):
    for a, b in REPL:
        tok = tok.replace(a, b)
    return tok if set(tok) <= REGULAR_CHARS else None


CACHE = {}


def parse(word):
    """Slot number (1 to 12) of each glyph, or None when the word is not regular."""
    if word in CACHE:
        return CACHE[word]
    slots = [""] * 12
    pos = 0
    for i, chars in enumerate(SLOTS):
        if pos < len(word) and word[pos] in chars:
            slots[i] = word[pos]
            pos += 1
    result = None
    if pos == len(word):
        for c, begin, end in PUSH:
            if slots[begin] == c and not any(slots[begin + 1:end + 1]):
                slots[begin], slots[end] = "", c
        result = [i + 1 for i, c in enumerate(slots) if c]
    CACHE[word] = result
    return result


def observed(words):
    cnt = Counter(words)
    common = {w for w, n in cnt.items() if n >= 2}
    hapax = sorted(w for w, n in cnt.items() if n == 1)
    regular = [w for w in hapax if parse(w)]
    split = {}
    for w in regular:
        cuts = [k for k in range(1, len(w)) if w[:k] in common and w[k:] in common]
        if cuts:
            split[w] = cuts
    dist = Counter()
    for w, cuts in split.items():
        s = parse(w)
        for k in cuts:
            dist["%d|%d" % (s[k - 1], s[k])] += 1 / len(cuts)
    n_split_all = sum(1 for w in hapax
                      if any(w[:k] in common and w[k:] in common for k in range(1, len(w))))
    readable = len(words)
    info = {
        "readable": readable,
        "regular_token_pct": 100 * sum(n for w, n in cnt.items() if parse(w)) / readable,
        "regular_type_pct": 100 * sum(1 for w in cnt if parse(w)) / len(cnt),
        "hapax_regular": len(regular),
        "split": len(split),
        "split_pct": 100 * len(split) / len(regular),
        "split_all_pct": 100 * n_split_all / len(hapax),
    }
    return info, common, set(cnt), split, dist


def percentile(values, q):
    s = sorted(values)
    x = q * (len(s) - 1)
    lo = math.floor(x)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (x - lo)


def null(split, dist, seed):
    rng = random.Random(seed)
    n = len(split)
    words = []
    expected = Counter()
    for w in sorted(split):
        s = parse(w)
        bounds = ["%d|%d" % (s[k - 1], s[k]) for k in range(1, len(s))]
        words.append(bounds)
        for b in bounds:
            expected[b] += 1 / len(bounds) / n
    top = max(dist.values())
    maxima = []
    ge = Counter()
    rnd = rng.random
    for _ in range(DRAWS):
        c = Counter([b[int(rnd() * len(b))] for b in words])
        maxima.append(max(c.values()) / n)
        for b, v in dist.items():
            if c[b] >= v - 1e-9:
                ge[b] += 1
    boot = random.Random(seed + 1)
    meds, tails = [], []
    for _ in range(BOOT):
        sample = boot.choices(maxima, k=DRAWS)
        meds.append(100 * percentile(sample, 0.5))
        tails.append(100 * percentile(sample, 0.99))

    def sd(v):
        m = sum(v) / len(v)
        return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))

    return {
        "p_max": (1 + sum(m >= top / n - 1e-9 for m in maxima)) / (DRAWS + 1),
        "median_pct": 100 * percentile(maxima, 0.5), "median_se": sd(meds),
        "p99_pct": 100 * percentile(maxima, 0.99), "p99_se": sd(tails),
        "p_t": {b: (1 + ge[b]) / (DRAWS + 1) for b in dist},
        "expected_pct": {b: 100 * expected[b] for b in dist},
    }


def random_joins(common, types):
    words = sorted(common)
    out = Counter()
    total = 0
    for a in words:
        for b in words:
            joined = a + b
            if joined in types:
                continue
            s = parse(joined)
            if s:
                out["%d|%d" % (s[len(a) - 1], s[len(a)])] += 1
                total += 1
    return {"joins": total, "pct": {k: 100 * v / total for k, v in out.items()}}


def main():
    res = {}
    shared = {}
    texts = [("ZL", "ZL3b-n.txt", False), ("IT", "IT2a-n.txt", False),
             ("ZLjoin", "ZL3b-n.txt", True)]
    for t, (tag, name, join) in enumerate(texts):
        data = read(name, join)
        for s, section in enumerate("AB"):
            toks = data[section]
            words = [w for w in toks if w]
            info, common, types, split, dist = observed(words)
            info["tokens"] = len(toks)
            info["readable_pct"] = 100 * len(words) / len(toks)
            n = len(split)
            top = max(sorted(dist), key=dist.get)
            entry = {"info": info, "top": top, "top_pct": 100 * dist[top] / n,
                     "weighted": dict(dist), "pct": {b: 100 * v / n for b, v in dist.items()},
                     "null": null(split, dist, 1268 + 10 * t + s)}
            if tag != "ZLjoin":
                entry["random_joins"] = random_joins(common, types)
            res[tag + "_" + section] = entry
            shared[tag + "_" + section] = set(split)
    for section in "AB":
        res["shared_" + section] = len(shared["ZL_" + section] & shared["IT_" + section])
    with open(sys.argv[1], "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    for k in ["%s_%s" % (t, s) for t in ("ZL", "IT", "ZLjoin") for s in "AB"]:
        e = res[k]
        i, z = e["info"], e["null"]
        print(k, i["tokens"], round(i["readable_pct"], 1), round(i["regular_token_pct"], 1),
              round(i["regular_type_pct"], 1), "hapax_reg", i["hapax_regular"], "split", i["split"],
              round(i["split_pct"], 1), round(i["split_all_pct"], 1), "top", e["top"],
              round(e["top_pct"], 1), "p_max", round(z["p_max"], 4), "null",
              round(z["median_pct"], 2), round(z["p99_pct"], 2), "joins35",
              round(e.get("random_joins", {}).get("pct", {}).get("3|5", 0), 1))
    print("shared", res["shared_A"], res["shared_B"])


main()
