import json, random, re, sys
from collections import Counter
from pathlib import Path

SRC = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
WORD = re.compile(r"[a-z]+")


def parse(comma_splits):
    """[(page, illustration type, locus, locus type, words)]"""
    pages, loci = {}, []
    for line in SRC.read_text(encoding="latin-1").splitlines():
        if line.startswith("#") or not line.startswith("<"):
            continue
        head = re.match(r"<(f[^.>]+)>\s*(.*)", line)
        if head:
            m = re.search(r"\$I=(\w)", head.group(2))
            pages[head.group(1)] = m.group(1) if m else ""
            continue
        m = re.match(r"<(f[^.>]+)\.(\w+),.(\w)(\w?)[^>]*>\s*(.*)", line)
        if not m:
            raise ValueError(line)
        page, num, kind, sub, text = m.groups()
        text = re.sub(r"<!.*?>", "", text)
        text = text.replace("<%>", "").replace("<$>", "")
        text = text.replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = text.replace("{", "").replace("}", "")
        text = text.replace(",", "." if comma_splits else "")
        words = [w for w in re.split(r"[.\s]+", text) if w]
        loci.append((page, pages[page], f"{page}.{num}", kind + sub, words))
    return pages, loci


def sets(comma_splits):
    pages, loci = parse(comma_splits)
    running, labels, herbal, first, dropped, seen = [], [], [], [], [], set()
    label_locus = []
    for page, ill, locus, kind, words in loci:
        if kind[0] == "P":
            is_first = False
            if ill == "H" and page not in seen and words:
                seen.add(page)
                is_first = True
                if WORD.fullmatch(words[0]):
                    first.append(words[0])
                else:
                    dropped.append(page)
            for i, w in enumerate(words):
                if WORD.fullmatch(w):
                    running.append(w)
                    if ill == "H" and not (is_first and i == 0):
                        herbal.append(w)
        elif kind[0] == "L":
            if words and all(WORD.fullmatch(w) for w in words):
                labels.extend(words)
                label_locus.extend((w, locus) for w in words)
    return dict(running=running, labels=labels, herbal=herbal, first=first, dropped=dropped,
                label_locus=label_locus, herbal_pages=sum(v == "H" for v in pages.values()))


CUTS = {}


def cuts(word):
    if word not in CUTS:
        g = GLYPH.findall(word)
        CUTS[word] = [("".join(g[:i]), "".join(g[i:])) for i in range(1, len(g))]
    return CUTS[word]


def glen(word):
    return len(GLYPH.findall(word))


def splits(word, total, minus):
    return any(total[a] - minus.get(a, 0) >= 5 and total[b] - minus.get(b, 0) >= 5
               for a, b in cuts(word))


def score(tokens, total, minus):
    ones = [w for w, c in Counter(tokens).items() if c == 1]
    hit = [w for w in ones if splits(w, total, minus)]
    return ones, hit


def quantile(values, q):
    v = sorted(values)
    pos = q * (len(v) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (pos - lo)


def summary(values):
    return dict(median=quantile(values, .5), lo=quantile(values, .025), hi=quantile(values, .975))


def boot_se(values, rng):
    stats = {k: [] for k in ("median", "lo", "hi")}
    for _ in range(2000):
        s = summary(rng.choices(values, k=len(values)))
        for k in stats:
            stats[k].append(s[k])
    out = {}
    for k, v in stats.items():
        m = sum(v) / len(v)
        out[k] = (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** .5
    return out


def pval(j, null):
    return (1 + sum(x >= j for x in null)) / (len(null) + 1)


def run_set(tokens, pool):
    total = Counter(pool)
    ones, hit = score(tokens, total, {})
    j = len(hit) / len(ones)
    rng = random.Random(599)
    n = len(tokens)
    null = {k: [] for k in ("j", "ones_per_token", "split_per_token", "lenj", "absent")}
    set_len = Counter(glen(w) for w in ones)
    absent = [w for w in ones if w not in total]
    for _ in range(1000):
        sample = rng.sample(pool, n)
        minus = Counter(sample)
        o, h = score(sample, total, minus)
        hs = set(h)
        null["j"].append(len(h) / len(o))
        null["ones_per_token"].append(len(o) / n)
        null["split_per_token"].append(len(h) / n)
        by, byh = Counter(glen(w) for w in o), Counter(glen(w) for w in h)
        have = [k for k in set_len if by[k]]
        null["lenj"].append(sum(set_len[k] * byh[k] / by[k] for k in have) / sum(set_len[k] for k in have))
        oa = [w for w in o if total[w] - minus[w] == 0]
        null["absent"].append(sum(w in hs for w in oa) / len(oa))
    se_rng = random.Random(12870)
    out = dict(tokens=n, one_off=len(ones), split=len(hit), j=j,
               ones_per_token=len(ones) / n, split_per_token=len(hit) / n,
               pool=len(pool), common=sum(c >= 5 for c in total.values()))
    for key, values in null.items():
        out["null_" + key] = summary(values)
        out["se_" + key] = boot_se(values, se_rng)
    hitset = set(hit)
    absent_j = sum(w in hitset for w in absent) / len(absent)
    out.update(p=pval(j, null["j"]), lenj_p=pval(j, null["lenj"]),
               absent_j=absent_j, absent_n=len(absent), absent_p=pval(absent_j, null["absent"]),
               split_token_p=pval(len(hit) / n, null["split_per_token"]))
    return out, null["j"], ones, hit


def planted(tokens, total, ones, seed):
    rng = random.Random(seed)
    common = sorted(w for w, c in total.items() if c >= 5)
    chosen = rng.sample(sorted(ones), len(ones) // 2)
    present, repl = set(tokens), {}
    for w in chosen:
        while True:
            join = rng.choice(common) + rng.choice(common)
            if join not in present:
                break
        present.add(join)
        repl[w] = join
    o, h = score([repl.get(w, w) for w in tokens], total, {})
    return len(repl), len(h) / len(o)


def calibration(n, pool, null):
    total = Counter(pool)
    rng = random.Random(5991)
    count = 0
    for _ in range(200):
        sample = rng.sample(pool, n)
        o, h = score(sample, total, Counter(sample))
        count += pval(len(h) / len(o), null) < .05
    return count


def parts(tokens, total):
    ones, hit = score(tokens, total, {})
    firsts, seconds, chosen = Counter(), Counter(), []
    for w in hit:
        good = [(a, b) for a, b in cuts(w) if total[a] >= 5 and total[b] >= 5]
        a, b = max(good, key=lambda c: min(total[c[0]], total[c[1]]))
        firsts[a] += 1
        seconds[b] += 1
        chosen.append((w, a, b))
    mean = lambda x: sum(x) / len(x)
    common = [w for w, c in total.items() if c >= 5]
    uses = firsts + seconds
    return dict(
        first_len=mean([glen(a) for _, a, _ in chosen]), second_len=mean([glen(b) for _, _, b in chosen]),
        all_len=mean([glen(p) for _, a, b in chosen for p in (a, b)]),
        common_type_len=mean([glen(w) for w in common]),
        common_token_len=sum(glen(w) * total[w] for w in common) / sum(total[w] for w in common),
        split_len=mean([glen(w) for w in hit]), distinct=len(uses),
        top=[[p, c, firsts[p], seconds[p], total[p]]
             for p, c in sorted(uses.items(), key=lambda x: (-x[1], x[0]))[:15]],
    ), chosen


def main(outdir):
    out = {}
    d = sets(False)
    pools = dict(labels=d["running"], first=d["herbal"])
    out["dropped"] = len(d["dropped"])
    out["herbal_pages"] = d["herbal_pages"]
    joins = []
    for name in ("labels", "first"):
        tokens, pool = d[name], pools[name]
        res, null, ones, hit = run_set(tokens, pool)
        total = Counter(pool)
        res["calibration"] = calibration(len(tokens), pool, null)
        res["parts"], chosen = parts(tokens, total)
        if name == "labels":
            k, j = planted(tokens, total, ones, 5990)
            rng = random.Random(12871)
            more = [planted(tokens, total, ones, rng.getrandbits(63))[1] for _ in range(200)]
            m = sum(more) / len(more)
            res["planted"] = dict(replaced=k, j=j, p=pval(j, null),
                                  se=(sum((x - m) ** 2 for x in more) / 199) ** .5)
            where = {}
            for w, loc in d["label_locus"]:
                where.setdefault(w, loc)
            joins = sorted((where[w], w, a, b) for w, a, b in chosen)
        out[name] = res
    total = Counter(d["running"])
    o = [w for w, c in total.items() if c == 1]
    h = sum(splits(w, total, {}) for w in o)
    out["running"] = dict(tokens=len(d["running"]), one_off=len(o), split=h, j=h / len(o))
    gallows = lambda ws: sum(w[0] in "tkpf" for w in ws) / len(ws)
    out["gallows_first"] = gallows(d["first"])
    out["gallows_herbal"] = gallows(d["herbal"])
    c = sets(True)
    for name, pool in (("labels", c["running"]), ("first", c["herbal"])):
        res = run_set(c[name], pool)[0]
        out[name]["comma"] = dict(j=res["j"], median=res["null_j"]["median"], p=res["p"],
                                  tokens=res["tokens"])
    outdir = Path(outdir)
    (outdir / "recount.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    (outdir / "label_joins.tsv").write_text(
        "locus\tword\tfirst\tsecond\n" + "".join("\t".join(r) + "\n" for r in joins))


if __name__ == "__main__":
    main(sys.argv[1])
