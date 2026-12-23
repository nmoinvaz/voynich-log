"""Independent recount of T875: opening gallows against the body's glyph shares."""
import argparse
import ctypes
import hashlib
import math
import os
import random
import re
import sys

DATA = "C:/Users/nathan/Source/voynich-log/dl/ivtff"
READINGS = (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt"))
HEADS = "ptkf"
CATS = ("all", "first", "last")

# Every step the T875 plan leaves open. The first value is the blind reading.
DEFAULTS = {
    "comma": "split",         # split | join
    "apostrophe": "drop",     # drop | keep (keep: its own unit)
    "bracket": "first",       # first | unreadable
    "brace": "letters",       # letters | unreadable
    "entity": "unit",         # unit | drop | unreadable
    "compound": "chsh",       # chsh | letters
    "head_bench": "benched",  # benched | plain
    "first_para": "page",     # page | eligible | none
    "page_mean": "eligible",  # eligible | all_b
    "sd": "weighted",         # weighted | plain
    "locus": "P",             # P | P0P1Pb
    # A word that cleans to nothing. The blind pass skipped it; T875 keeps it as "?".
    "empty_word": "placeholder",  # placeholder | skip
}


def read_pages(path):
    pages = []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for number, line in enumerate(handle, 1):
            line = line.rstrip("\r\n")
            head = re.match(r"<(f[^.>]+)>\s*(.*)", line)
            if head:
                language = re.search(r"\$L=(\w)", head.group(2))
                pages.append({"page": head.group(1), "lang": language and language.group(1), "loci": []})
                continue
            locus = re.match(r"<(f[^.>]+)\.[^,>]+,.([A-Za-z0-9]+)[^>]*>\s*(.*)", line)
            if locus and pages and locus.group(1) == pages[-1]["page"]:
                pages[-1]["loci"].append((number, locus.group(2), locus.group(3)))
    return pages


def words_of(text, opt):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    if opt["bracket"] == "first":
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    else:
        text = re.sub(r"\[[^\]]*\]", "?", text)
    if opt["entity"] != "unit":
        text = re.sub(r"@\d+;", "" if opt["entity"] == "drop" else "?", text)
    text = text.replace(",", "." if opt["comma"] == "split" else "")
    words = []
    for word in re.split(r"[.\s]+", text):
        if not word:
            continue
        word = re.sub(r"\{([^}]*)\}", r"\1" if opt["brace"] == "letters" else "?", word)
        word = re.sub(r"[{}]", "", word)
        if opt["apostrophe"] == "drop":
            word = word.replace("'", "")
        if word:
            words.append(word)
        elif opt["empty_word"] == "placeholder":
            words.append("?")
    return words


def units_of(word, opt):
    compound = r"c[ptkf]h|ch|sh|@\d+;|." if opt["compound"] == "chsh" else r"@\d+;|."
    units = []
    for unit in re.findall(compound, word):
        if re.fullmatch(r"c[ptkf]h", unit):
            units.append("BENCH")
        elif unit in ("p", "t", "k", "f"):
            units.append("GALLOWS")
        else:
            units.append(unit)
    return units


def head_letter(word, opt):
    pattern = r"(?:c([ptkf])h|([ptkf]))" if opt["head_bench"] == "benched" else r"()([ptkf])"
    found = re.match(pattern, word)
    return (found.group(1) or found.group(2)) if found else None


def paragraphs(pages, opt):
    out, dropped = [], []
    for page in pages:
        current, index = None, 0
        for number, kind, text in page["loci"]:
            if opt["locus"] == "P":
                wanted = kind.startswith("P")
            else:
                wanted = kind in ("P0", "P1", "Pb")
            if not wanted:
                continue
            if "<%>" in text:
                if current:
                    dropped.append(current["line"])
                current = {"page": page["page"], "lang": page["lang"], "line": number, "rows": []}
            if current:
                current["rows"].append(text)
                if "<$>" in text:
                    current["index"] = index
                    index += 1
                    out.append(current)
                    current = None
        if current:
            dropped.append(current["line"])
    for para in out:
        first = words_of(para["rows"][0], opt)
        para["head_word"] = first[0] if first else ""
        para["head"] = head_letter(para["head_word"], opt)
        para["body"] = [w for row in para["rows"][1:] for w in words_of(row, opt) if "?" not in w]
    return out, dropped


def eligible(paras):
    keep = [p for p in paras if p["lang"] == "B" and p["head"] and p["body"]]
    count = {}
    for para in keep:
        count[para["page"]] = count.get(para["page"], 0) + 1
    return [p for p in keep if count[p["page"]] >= 2]


def counts_of(words, opt):
    counts = {cat: {} for cat in CATS}
    for word in words:
        units = units_of(word, opt)
        if not units:
            continue
        for cat, chosen in (("all", units), ("first", units[:1]), ("last", units[-1:])):
            for unit in chosen:
                counts[cat][unit] = counts[cat].get(unit, 0) + 1
    return counts


def features_of(bodies, opt):
    pooled = {cat: {} for cat in CATS}
    for body in bodies:
        for cat in CATS:
            for unit, n in body[cat].items():
                pooled[cat][unit] = pooled[cat].get(unit, 0) + n
    features = []
    for cat in CATS:
        total = sum(pooled[cat].values())
        # 100 * n >= total is the exact form of share >= 1%.
        features += [(cat, u) for u, n in sorted(pooled[cat].items()) if 100 * n >= total]
    return features


def residuals(paras, pool, opt):
    """Weighted residuals from page means and the first-paragraph flag, in sd units."""
    counts = [counts_of(p["body"], opt) for p in paras]
    features = features_of(counts, opt)

    def vector(c):
        totals = {cat: sum(c[cat].values()) for cat in CATS}
        return [c[cat].get(u, 0) / totals[cat] if totals[cat] else 0.0 for cat, u in features]

    weights = [len(p["body"]) for p in paras]
    x = [vector(c) for c in counts]
    if opt["first_para"] == "eligible":
        lowest = {}
        for p in paras:
            lowest[p["page"]] = min(lowest.get(p["page"], p["index"]), p["index"])
        flag = [float(p["index"] == lowest[p["page"]]) for p in paras]
    else:
        flag = [float(p["index"] == 0) if opt["first_para"] == "page" else 0.0 for p in paras]

    base = paras if opt["page_mean"] == "eligible" else pool
    base_x = x if base is paras else [vector(counts_of(p["body"], opt)) for p in base]
    base_w = [len(p["body"]) for p in base]
    base_flag = flag if base is paras else [float(p["index"] == 0 and opt["first_para"] != "none") for p in base]
    width = len(features)

    def demean(rows, flags, ws, pages):
        sums = {}
        for row, d, w, page in zip(rows, flags, ws, pages):
            s = sums.setdefault(page, [0.0, 0.0, [0.0] * width])
            s[0] += w
            s[1] += w * d
            s[2] = [a + w * b for a, b in zip(s[2], row)]
        return {page: (s[1] / s[0], [a / s[0] for a in s[2]]) for page, s in sums.items()}

    means = demean(base_x, base_flag, base_w, [p["page"] for p in base])
    dx = [[a - b for a, b in zip(row, means[p["page"]][1])] for row, p in zip(base_x, base)]
    dd = [d - means[p["page"]][0] for d, p in zip(base_flag, base)]
    bottom = sum(w * d * d for w, d in zip(base_w, dd))
    slope = [sum(w * d * r[j] for w, d, r in zip(base_w, dd, dx)) / bottom if bottom else 0.0
             for j in range(width)]
    res = []
    for row, d, p in zip(x, flag, paras):
        mean_d, mean_x = means[p["page"]]
        res.append([a - b - s * (d - mean_d) for a, b, s in zip(row, mean_x, slope)])
    sd = []
    for j in range(width):
        if opt["sd"] == "weighted":
            sd.append(math.sqrt(sum(w * r[j] ** 2 for w, r in zip(weights, res)) / sum(weights)))
        else:
            sd.append(math.sqrt(sum(r[j] ** 2 for r in res) / len(res)))
    z = [[r[j] / sd[j] if sd[j] > 0 else 0.0 for j in range(width)] for r in res]
    return features, weights, z


def statistic(labels, weights, weighted):
    total = 0.0
    for head in HEADS:
        rows = [i for i, h in enumerate(labels) if h == head]
        if rows:
            summed = map(sum, zip(*[weighted[i] for i in rows]))
            total += sum(v * v for v in summed) / sum(weights[i] for i in rows)
    return total


def test(paras, pool, opt, seed, draws):
    features, weights, z = residuals(paras, pool, opt)
    weighted = [[w * v for v in row] for w, row in zip(weights, z)]
    labels = [p["head"] for p in paras]
    groups = {}
    for i, p in enumerate(paras):
        groups.setdefault(p["page"], []).append(i)
    true = statistic(labels, weights, weighted)
    rng = random.Random(seed)
    total, square, above = 0.0, 0.0, 0
    for _ in range(draws):
        shuffled = labels[:]
        for rows in groups.values():
            drawn = [labels[i] for i in rows]
            rng.shuffle(drawn)
            for i, head in zip(rows, drawn):
                shuffled[i] = head
        value = statistic(shuffled, weights, weighted)
        total += value
        square += value * value
        above += value >= true * (1 - 1e-12)
    mean = total / draws
    se = math.sqrt(max(square / draws - mean * mean, 0.0) / draws)
    return {"features": len(features), "T": true, "mean": mean, "ratio": true / mean,
            "ratio_se": true / mean * se / mean, "above": above, "draws": draws}


def run(path, opt, seed, draws):
    paras, dropped = paragraphs(read_pages(path), opt)
    chosen = eligible(paras)
    pool = [p for p in paras if p["lang"] == "B" and p["body"]
            and p["page"] in {c["page"] for c in chosen}]
    out = {"paragraphs": len(chosen), "pages": len({p["page"] for p in chosen}),
           "heads": {h: sum(p["head"] == h for p in chosen) for h in HEADS},
           "dropped": dropped, "rows": chosen}
    if draws:
        out.update(test(chosen, pool, opt, seed, draws))
    return out


def lower_priority():
    if os.name == "nt":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint)
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--draws", type=int, default=9999)
    parser.add_argument("--set", action="append", default=[], help="convention=value")
    args = parser.parse_args()
    lower_priority()
    opt = dict(DEFAULTS, **dict(item.split("=", 1) for item in args.set))
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "recount.csv"), "w", newline="\n") as out, \
            open(os.path.join(args.out, "paragraphs.csv"), "w", newline="\n") as rows:
        out.write("reading,quantity,value\n")
        rows.write("reading,file,line,page,head,head_word,body_words\n")
        for label, name in READINGS:
            path = f"{DATA}/{name}"
            got = run(path, opt, f"1028:{label}", args.draws)
            with open(path, "rb") as handle:
                digest = hashlib.sha256(handle.read()).hexdigest()
            values = [("sha256", digest), ("paragraphs", got["paragraphs"]), ("pages", got["pages"])]
            values += [(f"heads_{h}", n) for h, n in got["heads"].items()]
            values += [("open_paragraphs_dropped", len(got["dropped"])), ("features", got["features"]),
                       ("T", f"{got['T']:.6f}"), ("shuffle_mean", f"{got['mean']:.6f}"),
                       ("ratio", f"{got['ratio']:.6f}"), ("ratio_se", f"{got['ratio_se']:.6f}"),
                       ("shuffles_at_or_above", got["above"]), ("draws", got["draws"]),
                       ("p", f"{(1 + got['above']) / (1 + got['draws']):.4f}")]
            for key, value in values:
                out.write(f"{label},{key},{value}\n")
                print(label, key, value)
            for p in got["rows"]:
                rows.write(f"{label},{name},{p['line']},{p['page']},{p['head']},"
                           f"\"{p['head_word']}\",{len(p['body'])}\n")


if __name__ == "__main__":
    sys.exit(main())
