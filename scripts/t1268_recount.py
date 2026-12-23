"""Recount of T558 under the reviewed code's conventions. Usage: python3 t1268_recount.py OUTDIR"""
import json, math, os, random, re, sys
from collections import Counter

IVTFF = os.path.expanduser("~/Source/voynich-log/dl/ivtff")
DRAWS, BOOT, PLANT_N = 10000, 200, 450
SLOTS = ["qsd", "oy", "lr", "kptf", "SC", "KPTF", "eEB", "sd", "oa", "iJU", "dlrmn", "y"]
PUSH = [("y", 1, 11), ("d", 0, 10), ("d", 7, 10), ("r", 2, 10), ("l", 2, 10),
        ("o", 1, 8), ("d", 0, 7), ("s", 0, 7)]
SLOT_CHARS = set("oeEBCSyadiJUkKlrstTnqpPmfF")
UNITS = [("ckh", "K"), ("cfh", "F"), ("cth", "T"), ("cph", "P"), ("ch", "C"), ("sh", "S"),
         ("c", "0"), ("h", "0"), ("eee", "B"), ("ee", "E"), ("iii", "U"), ("ii", "J")]
UNIT = re.compile("|".join(u for u, _ in UNITS))
TO = dict(UNITS)
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

# reviewed convention; the blind reading of each step is in BLIND
REVIEWED = dict(common=5, push=False, glyph="eva", vocab="readable")
BLIND = dict(common=2, push=True, glyph="slot")


def read(name, join_commas=False):
    out = {"A": [], "B": []}
    lang = {}
    with open(os.path.join(IVTFF, name), encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if join_commas and re.match(r"<f\d+[rv]\d?\.\d+,", line):
                head, text = re.match(r"^(<[^>]*>\s*)(.*)$", line).groups()
                line = head + text.replace(",", "")
            h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", line)
            if h:
                lang[h[1]] = h[2]
                continue
            m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", line)
            if not m or m[1] not in lang:
                continue
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
            t = re.sub(r"<[^>]*>", "", t)
            t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
            out[lang[m[1]]] += [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
    return out


SLOTCACHE, PARSECACHE = {}, {}


def to_slot(word):
    if word not in SLOTCACHE:
        s = UNIT.sub(lambda m: TO[m[0]], word)
        SLOTCACHE[word] = s if set(s) <= SLOT_CHARS else None
    return SLOTCACHE[word]


def parse(slotword, push):
    """Slot number (1 to 12) of each slot glyph, or None when not regular."""
    key = (slotword, push)
    if key not in PARSECACHE:
        slots, pos = [""] * 12, 0
        for i, chars in enumerate(SLOTS):
            if pos < len(slotword) and slotword[pos] in chars:
                slots[i] = slotword[pos]
                pos += 1
        result = None
        if pos == len(slotword):
            if push:
                for c, begin, end in PUSH:
                    if slots[begin] == c and not any(slots[begin + 1:end + 1]):
                        slots[begin], slots[end] = "", c
            result = [i + 1 for i, c in enumerate(slots) if c]
        PARSECACHE[key] = result
    return PARSECACHE[key]


def regular(word, push):
    s = to_slot(word)
    return bool(s) and parse(s, push) is not None


class Word:
    """Glyph strings of a word and the slot of each glyph."""

    def __init__(self, word, conv):
        slot = to_slot(word)
        nums = parse(slot, conv["push"]) if slot else None
        self.slots = None
        if nums is None:
            return
        if conv["glyph"] == "slot":
            spans = {"C": "ch", "S": "sh", "K": "ckh", "F": "cfh", "T": "cth", "P": "cph",
                     "E": "ee", "B": "eee", "J": "ii", "U": "iii"}
            self.glyphs = [spans.get(c, c) for c in slot]
            self.slots = nums
            return
        self.glyphs = GLYPH.findall(word)
        owner = [i for i, g in enumerate(self.glyphs) for _ in g]
        slots = [None] * len(self.glyphs)
        pos = 0
        for num in nums:
            m = UNIT.match(word, pos)
            end = pos + (len(m[0]) if m else 1)
            for e in range(owner[pos], owner[end - 1] + 1):
                if slots[e] is None:
                    slots[e] = num
            pos = end
        self.slots = slots


def analyze(words, conv):
    cnt = Counter(words)
    common = {w for w, n in cnt.items() if n >= conv["common"]}
    out = {"cnt": cnt, "common": common, "regular": 0, "unmapped": 0, "split": {},
           "dist": Counter(), "hapax": 0, "split_all": 0}
    for w, n in cnt.items():
        if n != 1:
            continue
        out["hapax"] += 1
        x = Word(w, conv)
        glyphs = x.glyphs if x.slots else GLYPH.findall(w)
        cuts = [k for k in range(1, len(glyphs))
                if "".join(glyphs[:k]) in common and "".join(glyphs[k:]) in common]
        out["split_all"] += bool(cuts)
        if not regular(w, conv["push"]):
            continue
        out["regular"] += 1
        if x.slots is None or None in x.slots:
            out["unmapped"] += 1
            continue
        if not cuts:
            continue
        bounds = ["%d|%d" % (x.slots[k - 1], x.slots[k]) for k in range(1, len(glyphs))]
        out["split"][w] = bounds
        for k in cuts:
            out["dist"][bounds[k - 1]] += 1 / len(cuts)
    return out


def premise(words, a, conv):
    cnt = a["cnt"]
    slot_tok = Counter()
    for w, n in cnt.items():
        if to_slot(w):
            slot_tok[to_slot(w)] += n
    readable = sum(slot_tok.values())
    return {
        "tokens": len(words), "readable_pct": 100 * readable / len(words),
        "tok_pct": 100 * sum(n for s, n in slot_tok.items() if parse(s, conv["push"])) / readable,
        "typ_pct": 100 * sum(1 for s in slot_tok if parse(s, conv["push"])) / len(slot_tok),
        "hapax_regular": a["regular"], "split": len(a["split"]),
        "split_pct": 100 * len(a["split"]) / a["regular"],
        "split_all_pct": 100 * a["split_all"] / a["hapax"], "unmapped": a["unmapped"],
    }


def sd(v):
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def null(a, seed, targets):
    rnd = random.Random(seed).random
    words = [a["split"][w] for w in sorted(a["split"])]
    n = len(words)
    top = max(a["dist"].values())
    maxima, ge = [], Counter()
    for _ in range(DRAWS):
        c = Counter([b[int(rnd() * len(b))] for b in words])
        maxima.append(max(c.values()) / n)
        for b in targets:
            ge[b] += c[b] >= a["dist"][b]
    s = sorted(maxima)
    boot = random.Random(seed + 1)
    meds, tails = [], []
    for _ in range(BOOT):
        r = sorted(boot.choices(maxima, k=DRAWS))
        meds.append(100 * r[DRAWS // 2])
        tails.append(100 * r[int(DRAWS * .99)])
    expected = Counter()
    for b in words:
        for x in b:
            expected[x] += 100 / len(b) / n
    return {
        "p_max": (1 + sum(m >= top / n for m in maxima)) / (DRAWS + 1),
        "median_pct": 100 * s[DRAWS // 2], "median_se": sd(meds),
        "p99_pct": 100 * s[int(DRAWS * .99)], "p99_se": sd(tails),
        "p_t": {b: (1 + ge[b]) / (DRAWS + 1) for b in targets},
        "expected_pct": {b: expected[b] for b in targets},
    }


def random_joins(a, conv):
    """{boundary: [joined word, ...]} over ordered pairs of common types."""
    order = sorted(a["common"], key=GLYPH.findall)
    out = {}
    for u in order:
        nu = None
        for v in order:
            w = u + v
            if w in a["cnt"] or not regular(w, conv["push"]):
                continue
            x = Word(w, conv)
            if x.slots is None or None in x.slots:
                continue
            if conv["glyph"] == "eva":
                nu = len(GLYPH.findall(u))
                if nu >= len(x.slots) or "".join(x.glyphs[:nu]) != u:
                    # the join fused two glyphs; keep the glyph count of the first word
                    nu = min(nu, len(x.slots) - 1)
            else:
                nu = len(to_slot(u))
                if nu >= len(x.slots):
                    continue
            out.setdefault("%d|%d" % (x.slots[nu - 1], x.slots[nu]), []).append(w)
    return out


def planted(words, a, rj, section, conv):
    rnd = random.Random(5400 + ord(section))
    ranked = sorted(rj.items(), key=lambda kv: -len(kv[1]))
    pair, avail = ranked[4]
    n = min(PLANT_N, len(avail))
    plant = rnd.sample(avail, n)
    ap = analyze(words + plant, conv)
    top = ap["dist"].most_common(2)
    k = len(ap["split"])
    res = null_p(ap, pair, 2000, 12680)
    out = {"pair": pair, "n": n, "avail": len(avail), "top": top[0][0], "top_pct": 100 * top[0][1] / k,
           "cap_pct": 100 * n / (n + len(a["split"])), "next": top[1][0], "next_pct": 100 * top[1][1] / k,
           "p": res}
    plant2 = rnd.sample([w for ws in rj.values() for w in ws], PLANT_N)
    an = analyze(words + plant2, conv)
    top = an["dist"].most_common(2)
    k = len(an["split"])
    out.update(r_top=top[0][0], r_top_pct=100 * top[0][1] / k, r_next=top[1][0],
               r_next_pct=100 * top[1][1] / k)
    return out


def null_p(a, pair, draws, seed):
    rnd = random.Random(seed).random
    words = [a["split"][w] for w in sorted(a["split"])]
    hits = sum(sum(b[int(rnd() * len(b))] == pair for b in words) >= a["dist"][pair]
               for _ in range(draws))
    return (hits + 1) / (draws + 1)


def run_section(words, conv, seed):
    a = analyze(words, conv)
    n = len(a["split"])
    targets = sorted(a["dist"])
    top = a["dist"].most_common(1)[0][0]
    entry = {"premise": premise(words, a, conv), "top": top, "top_pct": 100 * a["dist"][top] / n,
             "weighted": dict(a["dist"]), "pct": {b: 100 * v / n for b, v in a["dist"].items()},
             "top12": [b for b, _ in a["dist"].most_common(12)],
             "null": null(a, seed, targets)}
    return a, entry


def variant_row(conv, data):
    """Headline values when one step takes the blind reading."""
    row = {}
    for tag in ("ZL", "IT"):
        for s in "AB":
            a = analyze(data[tag][s], conv)
            n = len(a["split"])
            top = a["dist"].most_common(1)[0][0]
            row["%s_%s" % (tag, s)] = {"split": n, "top": top, "top_pct": 100 * a["dist"][top] / n,
                                       "pct35": 100 * a["dist"]["3|5"] / n}
    return row


def main():
    out = sys.argv[1]
    data = {"ZL": read("ZL3b-n.txt"), "IT": read("IT2a-n.txt"), "ZLjoin": read("ZL3b-n.txt", True)}
    res, splits = {}, {}
    for t, tag in enumerate(("ZL", "IT", "ZLjoin")):
        for s, section in enumerate("AB"):
            words = data[tag][section]
            a, entry = run_section(words, REVIEWED, 1268 + 10 * t + s)
            key = tag + "_" + section
            splits[key] = set(a["split"])
            if tag != "ZLjoin":
                rj = random_joins(a, REVIEWED)
                total = sum(map(len, rj.values()))
                entry["random_joins"] = {b: 100 * len(v) / total for b, v in rj.items()}
                entry["random_total"] = total
                if tag == "IT":
                    entry["planted"] = planted(words, a, rj, section, REVIEWED)
            res[key] = entry
    for s in "AB":
        res["shared_" + s] = len(splits["ZL_" + s] & splits["IT_" + s])
    res["variants"] = {name: variant_row(dict(REVIEWED, **{name: value}), data)
                       for name, value in BLIND.items()}
    res["variants"]["reviewed"] = variant_row(REVIEWED, data)
    raw = {}
    for tag, name in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        body = []
        with open(os.path.join(IVTFF, name), encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"<f\w+\.\w+,[^>]*>\s*(.*)", line)
                if m:
                    body.append(re.sub(r"<[^>]*>", " ", m[1]).strip())
        toks = [w for t in body for w in re.split(r"[.,\s]+", t) if w]
        raw[tag] = {"tokens_all_loci": len(toks), "commas": sum(t.count(",") for t in body),
                    "tokens_with_q": sum("?" in w for w in toks)}
    res["raw"] = raw
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "recount.json"), "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")


main()
