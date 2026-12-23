"""T1590: independent recount of T628's local-part share. Plan: results/t1590/plan.md.
Usage: python3.14 -I -B t1590_count.py OUTDIR [pilot]"""
import json, random, statistics, sys, time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAWS, SIZE, BOOT = 200, 4000, 2000
med = statistics.median


def model(L):
    stem = ROOT / "results" / "t595" / f"{L}_seed980"
    lines = iter([tuple(tuple(g) if isinstance(g, list) else g for g in w) for w in json.loads(s)]
                 for s in Path(f"{stem}.lines.jsonl").read_text().splitlines())
    pages = []
    for page in json.loads(Path(f"{stem}.layout.json").read_text()):
        words = []
        for para in page:
            for length in para:
                line = next(lines)
                assert len(line) == length
                words += line
        pages.append(words)
    assert next(lines, None) is None
    return pages


def planted(pages, L):
    rnd = random.Random(f"615 planted {L}")
    return [[rnd.choice(p) for _ in p] for p in pages]


def flat(pages, L):
    words = [w for p in pages for w in p]
    random.Random(f"615 flat {L}").shuffle(words)
    out, i = [], 0
    for p in pages:
        out.append(words[i:i + len(p)])
        i += len(p)
    return out


def samples(pages):
    rnd = random.Random(628)
    for _ in range(DRAWS):
        order = list(range(len(pages)))
        rnd.shuffle(order)
        words = []
        for i in order:
            words += pages[i]
            if len(words) >= SIZE:
                break
        assert len(words) >= SIZE
        yield words


def splits(words):
    """Each word seen once that cuts into two words seen 5 or more times, with its valid cuts."""
    count = Counter(words)
    common = {w for w, n in count.items() if n >= 5}
    out = {}
    for w, n in count.items():
        if n == 1:
            cuts = [(w[:i], w[i:]) for i in range(1, len(w)) if w[:i] in common and w[i:] in common]
            if cuts:
                out[w] = cuts
    return count, out


def joins(words):
    """t252_joins.joins as T592 reads it: one-off count, split share, examples."""
    count, out = splits(words)
    oneoff = sum(n == 1 for n in count.values())
    return oneoff, len(out) / oneoff if oneoff else 0.0, list(out)[:6]


def measure(words, section, total):
    count, split = splits(words)

    def local(part):
        return count[part] >= 5 and section[part] * len(words) < 5 * total

    return {"words": len(words), "oneoff": sum(n == 1 for n in count.values()), "splits": len(split),
            "local": sum(any(local(a) or local(b) for a, b in cuts) for cuts in split.values()),
            "both": sum(any(local(a) and local(b) for a, b in cuts) for cuts in split.values())}


def share(draws, key="local"):
    return [d[key] / d["splits"] for d in draws if d["splits"]]


STATS = {
    "share": lambda d: med(share(d)),
    "low": lambda d: min(share(d)),
    "high": lambda d: max(share(d)),
    "share_both": lambda d: med(share(d, "both")),
    **{k: (lambda d, k=k: med(x[k] for x in d)) for k in ("words", "splits", "local", "oneoff")},
}


def sd_boot(runs, stat):
    """runs: texts whose draws share page orders; the draw index is resampled once for all."""
    rnd = random.Random(1590)
    vals = []
    for _ in range(BOOT):
        idx = rnd.choices(range(DRAWS), k=DRAWS)
        vals.append(stat(*([r[i] for i in idx] for r in runs)))
    return statistics.stdev(vals)


def main():
    out = Path(sys.argv[1]).resolve()
    pilot = sys.argv[2:] == ["pilot"]
    start = time.time()
    res = {}
    for L in "AB":
        base = model(L)
        draws = {}
        for name, pages in (("model", base), ("planted", planted(base, L)), ("flat", flat(base, L))):
            section = Counter(w for p in pages for w in p)
            total = sum(section.values())
            gen = samples(pages)
            draws[name] = [measure(next(gen), section, total) for _ in range(1 if pilot else DRAWS)]
            if pilot:
                continue
            res.setdefault(L, {})[name] = {
                **{k: f(draws[name]) for k, f in STATS.items()},
                "section_words": total, "empty_draws": sum(not d["splits"] for d in draws[name]),
                "splits_low": min(d["splits"] for d in draws[name]), "splits_high": max(d["splits"] for d in draws[name]),
                "se": {k: sd_boot([draws[name]], f) for k, f in STATS.items()},
                "draws": [[d[k] for k in ("words", "oneoff", "splits", "local", "both")] for d in draws[name]],
            }
        if pilot:
            continue
        for key, name, stat in (("planted_ratio", "planted", lambda a, b: STATS["share"](a) / STATS["share"](b)),
                                ("flat_rel", "flat", lambda a, b: STATS["share"](a) / STATS["share"](b) - 1)):
            runs = [draws[name], draws["model"]]
            res[L][key] = stat(*runs)
            res[L][f"{key}_se"] = sd_boot(runs, stat)
    if pilot:
        print(f"one draw of 6 texts and loading: {time.time() - start:.2f} s")
        return
    c2 = all(res[L]["planted_ratio"] >= 1.5 for L in "AB")
    c3 = all(abs(res[L]["flat_rel"]) <= .10 for L in "AB")
    res["gates"] = {"planted": c2, "shuffled": c3}
    out.mkdir(parents=True, exist_ok=True)
    (out / "counts.json").write_text(json.dumps(res, indent=1) + "\n")
    for L in "AB":
        for name in ("model", "planted", "flat"):
            r = res[L][name]
            print(L, name, *(f"{k}={r[k]:.4f}" for k in ("share", "low", "high", "share_both")),
                  *(f"{k}={r[k]}" for k in ("words", "splits", "local", "oneoff", "section_words", "empty_draws",
                                            "splits_low", "splits_high")))
        print(L, f"planted_ratio={res[L]['planted_ratio']:.4f} flat_rel={res[L]['flat_rel']:+.4f}")
    print("gates", res["gates"])


if __name__ == "__main__":
    main()
