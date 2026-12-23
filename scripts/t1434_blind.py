"""First pass on same-start pairs within pages."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

GLYPH = re.compile("c[tkpf]h|[cs]h|[a-z]")


def parse(rows):
    group = None
    for row in rows:
        header = re.match(r"<(f\d+[rv]\d?)>", row)
        if header:
            tag = re.search(r"\$L=([AB])\b", row)
            group = (tag[1], header[1]) if tag else None
        loc = re.match(r"<((f\d+[rv]\d?)\.\d+),[@+*=~&]?P\w?>\s*(.*)", row)
        if not group or not loc or loc[2] != group[1]:
            continue
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", loc[3])
        text = re.sub(r"<[^>]*>|[{}]", "", text.replace("<->", "."))
        words = [tuple(GLYPH.findall(w)) for w in re.split("[.,]", text)
                 if re.fullmatch("[a-z]+", w)]
        if words:
            yield group[0], loc[1], words


def write(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        output = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        output.writeheader()
        output.writerows(rows)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def collect(lines):
    data = {label:defaultdict(list) for label in "AB"}
    for label, name, words in lines:
        data[label][name.split(".")[0]].append(words[0][0])
    return data


def matches(pages):
    counts = Counter(a for page in pages for a, b in zip(page, page[1:]) if a == b)
    counts["all"] = counts.total()
    return counts


def exact(pages):
    result = Counter()
    for page in pages:
        for sign, k in Counter(page).items():
            result[sign] += k*(k-1)/len(page)
    result["all"] = result.total()
    return result


def shuffle(pages, rng, draws):
    for _ in range(draws):
        copies = [list(page) for page in pages]
        for copy in copies:
            rng.shuffle(copy)
        yield matches(copies)


def deficits(observed, expected):
    return {g:max(0.0, expected[g]-observed[g]) for g in expected if g != "all"}


def summary(pages, simulations):
    observed = matches(pages)
    analytic = exact(pages)
    means = {g:sum(row[g] for row in simulations)/len(simulations) for g in analytic}
    missing = deficits(observed, means)
    total = sum(missing.values())
    for g in sorted(analytic):
        e = means[g]
        yield dict(glyph=g, observed=observed[g], expected=e, analytic=analytic[g],
                   ratio=observed[g]/e if e else "", share=100*missing.get(g,total)/total,
                   qualifies=int(g != "all" and e >= 30))


def run(data, out):
    lines = list(parse((data/"ZL3b-n.txt").read_text().splitlines()))
    results, sample = [], []
    for lang, group in collect(lines).items():
        pages = list(group.values())
        draws = list(shuffle(pages, random.Random(1434), 200))
        results.extend(dict(language=lang, **row) for row in summary(pages, draws))
        for name, starts in group.items():
            sample.append(dict(language=lang, page=name, lines=len(starts),
                               pairs=len(starts)-1, same=matches([starts])["all"]))
    write(out/"summary.csv", results)
    write(out/"pages.csv", sample)


def test(mutate):
    raw = ["<f1r> $L=A", "<f1r.1,@P0> <%>?.[ckh:t]y", "<f1r.2,+P0> {ckh}.y",
           "<f1r.3,@P0> ckh,ab", "<f1r.4,+L0> ckh", "<f1r2> $L=A", "<f1r2.1,@P0> ckh",
           "<f2r> $L=B", "<f2r.1,@P0> sh"]
    data = collect(parse(raw))
    require(data["B"]["f2r"] == ["sh"], "group")
    pairs = matches(data["A"].values())
    require(pairs == Counter(ckh=2, all=2+int(mutate)), "overlap and page")
    toy = ["aab", "bb"]
    require(exact(toy)["a"] == 2/3 and exact(toy)["b"] == 1, "analytic")
    require(all(x["b"] == 1 for x in shuffle(toy, random.Random(7), 12)), "shuffle")
    require(deficits(Counter(a=4), dict(a=2, b=3, all=5)) == {"a":0, "b":3}, "clip")
    sample = [matches([p, "bb"]) for p in ("aab", "aba", "baa")]
    rows = {r["glyph"]:r for r in summary(["aba", "bb"],sample)}
    require(math.isclose(rows["a"]["share"], 100) and math.isclose(rows["all"]["ratio"], .6), "normalization")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(*map(Path, sys.argv[1:]))
