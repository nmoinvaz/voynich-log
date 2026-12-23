"""The recount under the reviewed code's conventions for the steps in results/t1287/unstated.csv."""
import json, random, re, statistics, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1287_recount as B  # noqa: E402

PAGE = r"f\d+[rv]\d?"


def sets(comma_splits, skip=()):
    info = {}
    lines = B.SRC.read_text(encoding="utf-8").splitlines()
    for line in lines:
        m = re.match(r"<(f\w+)>\s+<!(.*)>", line)
        if m:
            info[m[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", m[2])).get("I")
    running, labels, herbal, first, dropped, seen, label_locus = [], [], [], [], [], set(), []
    page_rule = r"f\w+" if "pages" in skip else PAGE
    for line in lines:
        m = re.match(rf"<({page_rule})\.(\d+),[@+*=~&-]?([A-Z]\w?)>\s*(.*)", line)
        if not m or m[3][0] not in "LP":
            continue
        page, num, kind, text = m.groups()
        text = text.replace("<->", ".")
        if "gap" in skip:
            text = text.replace("<~>", ".")
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).strip()
        text = text.replace(",", "." if comma_splits else "")
        words = [p if B.WORD.fullmatch(p) else None for p in text.split(".") if p]
        if kind[0] == "L":
            if words and all(words):
                labels += words
                label_locus += [(w, f"{page}.{num}") for w in words]
            continue
        ill = info.get(page)
        head = ill == "H" and page not in seen
        if head:
            seen.add(page)
            if words and words[0]:
                first.append(words[0])
            else:
                dropped.append((page, text.split(".")[0]))
        rest = [w for i, w in enumerate(words) if w and not (head and i == 0)]
        running += rest
        if ill == "H":
            herbal += rest
        if head and words and words[0]:
            running.append(words[0])
    return dict(running=running, labels=labels, herbal=herbal, first=first, dropped=dropped,
                label_locus=label_locus, herbal_pages=sum(v == "H" for v in info.values()),
                herbal_text_pages=len(seen), info=info)


def nearest(values, q):
    v = sorted(values)
    return v[int(q * len(v))]


def summary(values):
    return dict(median=statistics.median(values), lo=nearest(values, .025), hi=nearest(values, .975))


B.summary = summary


def planted_one(tokens, total, seed):
    rng = random.Random(seed)
    ones = [w for w, c in Counter(tokens).items() if c == 1]
    common = sorted((w for w, c in total.items() if c >= 5), key=B.GLYPH.findall)
    assert not any(w.startswith("h") for w in common)
    used, repl = set(tokens), {}
    for w in rng.sample(ones, len(ones) // 2):
        join = w
        while join in used:
            join = rng.choice(common) + rng.choice(common)
        used.add(join)
        repl[w] = join
    o, h = B.score([repl.get(w, w) for w in tokens], total, {})
    return dict(replaced=len(repl), one_off=len(o), split=len(h), j=len(h) / len(o))


def length_weighted(tokens, pool, set_ones):
    """One-off lengths binned to 2..9; a bin a draw lacks takes the rate over all draws."""
    total = Counter(pool)
    rng = random.Random(599)
    size = lambda w: min(max(B.glen(w), 2), 9)
    weight = Counter(map(size, set_ones))
    per, all_n, all_hit = [], Counter(), Counter()
    for _ in range(1000):
        sample = rng.sample(pool, len(tokens))
        o, h = B.score(sample, total, Counter(sample))
        a, b = Counter(map(size, o)), Counter(map(size, h))
        per.append((a, b))
        all_n += a
        all_hit += b
    return [sum(k * (b[n] / a[n] if a[n] else all_hit[n] / all_n[n]) for n, k in weight.items()) / len(set_ones)
            for a, b in per]


def main(outdir):
    d = sets(False)
    out = dict(herbal_pages=d["herbal_pages"], herbal_text_pages=d["herbal_text_pages"],
               dropped=len(d["dropped"]), dropped_words=d["dropped"])
    calib_rng = random.Random(5991)
    pools = dict(labels=d["running"], first=d["herbal"])
    joins = []
    for name in ("labels", "first"):
        tokens, pool = d[name], pools[name]
        res, null, ones, hit = B.run_set(tokens, pool)
        total = Counter(pool)
        weighted = length_weighted(tokens, pool, ones)
        res.update(null_lenj=summary(weighted), se_lenj=B.boot_se(weighted, random.Random(12870)),
                   lenj_p=B.pval(res["j"], weighted))
        count = 0
        for _ in range(200):
            sample = calib_rng.sample(pool, len(tokens))
            o, h = B.score(sample, total, Counter(sample))
            count += B.pval(len(h) / len(o), null) < .05
        res["calibration"] = count
        res["parts"], chosen = B.parts(tokens, total)
        res["common_singles"] = sorted(w for w, c in total.items() if c >= 5 and B.glen(w) == 1)
        if name == "labels":
            res["planted"] = planted_one(tokens, total, 5990)
            res["planted"]["p"] = B.pval(res["planted"]["j"], null)
            rng = random.Random(12871)
            more = [planted_one(tokens, total, rng.getrandbits(63))["j"] for _ in range(200)]
            res["planted"]["se"] = statistics.stdev(more)
            where = dict((w, loc) for w, loc in reversed(d["label_locus"]))
            joins = sorted((where[w], w, a, b) for w, a, b in chosen)
        out[name] = res
    total = Counter(d["running"])
    o = [w for w, c in total.items() if c == 1]
    h = sum(B.splits(w, total, {}) for w in o)
    out["running"] = dict(tokens=len(d["running"]), one_off=len(o), split=h, j=h / len(o))
    gallows = lambda ws: sum(w[0] in "tkpf" for w in ws) / len(ws)
    out["gallows_first"], out["gallows_herbal"] = gallows(d["first"]), gallows(d["herbal"])
    c = sets(True)
    for name, pool in (("labels", c["running"]), ("first", c["herbal"])):
        res = B.run_set(c[name], pool)[0]
        out[name]["comma"] = dict(j=res["j"], median=res["null_j"]["median"], p=res["p"],
                                  se_median=res["se_j"]["median"], tokens=res["tokens"])

    out["label_sections"] = dict(sorted(Counter(d["info"][loc.split(".")[0]] for _, loc in d["label_locus"]).items()))
    # which convention moves which count
    out["effect"] = {}
    for name, skip in (("reviewed", ()), ("fRos_kept", ("pages",)), ("gap_splits", ("gap",))):
        e = sets(False, skip)
        row = dict(running=len(e["running"]), herbal=len(e["herbal"]))
        for key, pool in (("labels", e["running"]), ("first", e["herbal"])):
            total = Counter(pool)
            o, h = B.score(e[key], total, {})
            row[key] = dict(tokens=len(e[key]), one_off=len(o), split=len(h), j=len(h) / len(o),
                            common=sum(n >= 5 for n in total.values()))
        out["effect"][name] = row
    outdir = Path(outdir)
    (outdir / "reviewed.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    (outdir / "label_joins_reviewed.tsv").write_text(
        "locus\tword\tfirst\tsecond\n" + "".join("\t".join(r) + "\n" for r in joins))


if __name__ == "__main__":
    main(sys.argv[1])
