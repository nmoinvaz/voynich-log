"""T1122: judge the recount against T977. Usage: DATADIR WORKTREE OUTDIR"""
import itertools, json, math, os, sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1122_recount as R

N, SEEDS = 1000, 20
PRINTED = {"ZL3b": dict(C=".008946", excess=0.87, upper=3.03, p=.246, margins=(73, 466, 22295)),
           "IT2a": dict(excess=1.71, upper=3.88, p=.118, margins=(74, 467, 22051))}
ALTERNATIVES = dict(pages=["rv"], para=["end", "mark"], comma=["join"], gap=["join"], apos=["keep"],
                    braces=["drop"], code=["unreadable"], alt=["second"], unreadable=["drop", "keep"], short=["keep"])


def load(data, o):
    return {r: R.layout(R.read(os.path.join(data, f), o), o) for r, f in R.FILES.items()}


def counts(pages):
    num = den = 0
    for _, stream, sizes, _ in pages:
        start = 0
        for z in sizes:
            num += R.same(stream[start:start + z])
            den += z * (z - 1) // 2
            start += z
    return (len(pages), sum(len(p[2]) for p in pages), sum(len(p[1]) for p in pages)), num / den


def bars(pub):
    s, m, p = pub["null_sd"], pub["null_mean"], pub["p"]
    se = s / math.sqrt(N)
    return dict(null_mean=3 * se, null_sd=3 * s / math.sqrt(2 * (N - 1)), excess=3 * se / m, upper=3 * se / m,
                p=3 * math.sqrt(p * (1 - p) / N))


def judge(mine, pub):
    key = dict(null_mean="mean", null_sd="sd", excess="excess", upper="upper", p="p")
    tol = bars(pub)
    return {k: (pub[k], mine[v], tol[k], abs(mine[v] - pub[k]) <= tol[k]) for k, v in key.items()}


def key_line(path, reading, key):
    """file:line of a reading's value in a counts.json."""
    inside = False
    with open(path) as fh:
        for n, line in enumerate(fh, 1):
            inside = inside or line.strip() == f'"{reading}": {{'
            if inside and line.strip().startswith(f'"{key}":'):
                return f"results/t1122/blind/counts.json:{n}"
    raise KeyError(key)


def brute_force():
    stream = [(i * i) % 7 for i in range(33)]
    sizes = [4, 9, 4, 11, 5]
    w = R.weigher(stream)
    got = [R.cut(w, z) for z in itertools.permutations(sizes)]
    mean = Fraction(sum(got), len(got))
    assert R.exact_moments(w, sizes) == (mean, sum((x - mean) ** 2 for x in got) / len(got))


def upper_se(pub):
    """Delta method: upper = (C + 1.645 sd - mean) / mean, with sd's own draw noise."""
    s, m, c = pub["null_sd"], pub["null_mean"], pub["C"]
    return s / m / math.sqrt(N) * math.sqrt((c / m) ** 2 + 1.645 ** 2 / 2)


def main():
    data, root, out = sys.argv[1:4]
    R.below_normal()
    brute_force()
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(root, "results/t977/score.json")) as fh:
        published = {r: c["score"] for r, c in json.load(fh)["cells"].items()}
    base = dict(R.DEFAULTS)
    main_pages = load(data, base)
    blind_pages = load(data, dict(base, **R.BLIND))

    checks = ["reading,cell,check,published,ours,tolerance,result,cases"]

    def row(reading, cell, check, pub, ours, tol, ok, cases=""):
        checks.append(f"{reading},{cell},{check},{pub},{ours},{tol},{'pass' if ok else 'FAIL'},{cases}")

    for reading, pages in (("blind", blind_pages), ("reviewed", main_pages)):
        for r, f in R.FILES.items():
            margins, c = counts(pages[r])
            have = {(p[0], n) for p in pages[r] for n in p[3]}
            lost = " ".join(f"{f}:{n}" for p in main_pages[r] for n in p[3] if (p[0], n) not in have)
            for name, a, b in zip(("pages", "paragraphs", "words"), PRINTED[r]["margins"], margins):
                row(reading, r, name, a, b, 0, a == b, lost if a != b else "")
            pub = published[r]["C"]
            ok = abs(c - pub) <= 1e-15
            row(reading, r, "C_vs_score_json", repr(pub), repr(c), 0, ok, lost if not ok else "")
            if "C" in PRINTED[r]:
                got = f"{c:.6f}".lstrip("0")
                row(reading, r, "C_printed", PRINTED[r]["C"], got, 0, got == PRINTED[r]["C"], lost if got != PRINTED[r]["C"] else "")

    for r in R.FILES:
        pub, pr = published[r], PRINTED[r]
        shown = (round(100 * pub["excess"], 2), round(100 * pub["upper"], 2), round(pub["p"], 3))
        row("published", r, "report_matches_score_json", " ".join(map(str, (pr["excess"], pr["upper"], pr["p"]))),
            " ".join(map(str, shown)), 0, shown == (pr["excess"], pr["upper"], pr["p"]))

    seeds = ["seed,reading,mean,sd,excess,upper,p,all_within"]
    spread = {r: [] for r in R.FILES}
    judged = {}
    for k in range(SEEDS):
        o = dict(base, seed="t1122" if k == 0 else f"t1122-{k}")
        for r in R.FILES:
            mine, _ = R.score(main_pages[r], r, o)
            v = judge(mine, published[r])
            ok = all(x[3] for x in v.values())
            spread[r].append((mine, ok))
            seeds.append(f"{o['seed']},{r},{mine['mean']!r},{mine['sd']!r},{mine['excess']!r},{mine['upper']!r},{mine['p']!r},{int(ok)}")
            if k == 0:
                judged[r] = mine
                for name, (a, b, tol, good) in v.items():
                    line = f"results/t1122/seeds.csv:{len(seeds)}"
                    row("reviewed", r, name, repr(a), repr(b), repr(tol), good, "" if good else line)

    for r in R.FILES:
        mine, _ = R.score(main_pages[r], r, dict(base, null="rotate"))
        a, b, tol, good = judge(mine, published[r])["excess"]
        row("control_word_rotation", r, "excess_must_fail", repr(a), repr(b), repr(tol), not good)
        mine_blind, _ = R.score(blind_pages[r], r, base)
        for name, (a, b, tol, good) in judge(mine_blind, published[r]).items():
            row("blind", r, name, repr(a), repr(b), repr(tol), good, "" if good else key_line(os.path.join(root, "results/t1122/blind/counts.json"), r, {"null_mean": "mean", "null_sd": "sd"}.get(name, name)))

    unstated = ["setting,adopted,alternative,reading,pages,paragraphs,words,C,margins_exact,C_exact"]
    for key, values in [(None, [None])] + list(ALTERNATIVES.items()):
        for value in values:
            o = dict(base, **({key: value} if key else {}))
            pages = load(data, o) if key else main_pages
            for r in R.FILES:
                margins, c = counts(pages[r])
                unstated.append(f"{key or 'none'},{base.get(key, '')},{value or ''},{r},{margins[0]},{margins[1]},{margins[2]},{c!r},"
                                f"{int(margins == PRINTED[r]['margins'])},{int(abs(c - published[r]['C']) <= 1e-15)}")

    post = ["reading,value,published,judged,exact,seed_mean,seed_sd,se,published_minus_exact_in_se,judged_within_3se"]
    for r in R.FILES:
        pub, ex, got = published[r], R.exact(main_pages[r]), [m for m, _ in spread[r]]
        se = dict(mean=pub["null_sd"] / math.sqrt(N), sd=pub["null_sd"] / math.sqrt(2 * (N - 1)),
                  excess=pub["null_sd"] / math.sqrt(N) / pub["null_mean"], upper=upper_se(pub))
        for k, pk in (("mean", "null_mean"), ("sd", "null_sd"), ("excess", "excess"), ("upper", "upper")):
            vals = [m[k] for m in got]
            avg = sum(vals) / len(vals)
            dev = math.sqrt(sum((v - avg) ** 2 for v in vals) / (len(vals) - 1))
            e = ex["exact_" + k]
            post.append(f"{r},{k},{pub[pk]!r},{got[0][k]!r},{e!r},{avg!r},{dev!r},{se[k]!r},{(pub[pk] - e) / se[k]:.2f},{int(abs(got[0][k] - pub[pk]) <= 3 * se[k])}")
        replay, _ = R.score(main_pages[r], r, dict(base, seed="977"))
        for k, pk in (("mean", "null_mean"), ("sd", "null_sd"), ("excess", "excess"), ("upper", "upper"), ("p", "p")):
            row("replay_t977_seed", r, pk, repr(pub[pk]), repr(replay[k]), 1e-12, abs(replay[k] - pub[pk]) <= 1e-12)

    for name, lines in (("checks.csv", checks), ("seeds.csv", seeds), ("unstated.csv", unstated), ("posthoc.csv", post)):
        with open(os.path.join(out, name), "w", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    print("\n".join(checks))
    print("\n".join(unstated))
    print("\n".join(post))
    for r, got in spread.items():
        print(r, "seeds within bars", sum(ok for _, ok in got), "of", len(got))
        for k in ("mean", "sd", "excess", "upper", "p"):
            vals = [m[k] for m, _ in got]
            print(" ", k, min(vals), sum(vals) / len(vals), max(vals))


if __name__ == "__main__":
    main()
