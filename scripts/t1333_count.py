"""Independent ring inventories, directed opening pairs and page-based nulls."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import csv
from hashlib import sha256
from math import floor, sqrt
from pathlib import Path
from random import Random
import re
from statistics import fmean, stdev

N, B = 10000, 2000
CLASSES = "qCHodystkpfX"
TARGET = ("yo", "yd", "oq", "dq", "sq", "qC", "qH")
TYPES = ("Cc", "Ri", "Ro")
VARIANTS = ("primary", "adjacent", "same_type", "starts_only")
LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
GLYPH = re.compile("c[kptf]h|ch|sh|[a-z]")


@dataclass
class Unit:
    page: str
    num: int
    marker: str
    kind: str
    source: int
    text: str
    label: str


def check(ok, why):
    if not ok:
        raise SystemExit(why)


def save(out, name, header, rows):
    with (out/name).open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def classify(word):
    if not re.fullmatch("[a-z]+", word):
        return ""
    glyph = GLYPH.match(word)[0]
    if glyph in ("ch", "sh"):
        return "C" if glyph == "ch" else "H"
    return glyph if glyph in CLASSES else "X"


def tokens(text):
    t = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    t = re.sub(r"<!.*?>|<@[^>]*>|[{}]", "", t)
    t = re.sub("<[^>]*>", "", re.sub(r"<[-~]>", ".", t))
    return [w for w in re.split("[.,]", t.strip()) if w]


def parse(lines, first=classify):
    units = []
    for src, raw in enumerate(lines, 1):
        match = LOC.match(raw)
        if match:
            p, n, m, k, text = match.groups()
            words = tokens(text)
            units.append(Unit(p, int(n), m, k, src, text, first(words[0]) if words else ""))
    return units


def chains(units, mode):
    result, active = defaultdict(list), {}
    for u in units:
        key = (u.page, u.kind if mode == "same_type" else "")
        if mode == "openers":
            eligible = u.kind.startswith("P")
            if u.marker == "@" or "<%>" in u.text:
                active.pop(key, None)
        elif mode == "labels":
            eligible = u.kind.startswith("L")
        else:
            eligible = u.kind in TYPES
        if not eligible:
            if mode == "adjacent":
                active.pop(key, None)
            continue
        if mode == "starts_only" and u.marker == "+":
            continue
        if not u.label:
            active.pop(key, None)
            continue
        if key not in active:
            active[key] = []
            result[u.page].append(active[key])
        active[key].append(u)
    return dict(result)


def edges(groups):
    return {p: [(u, v) for seq in runs for u, v in zip(seq, seq[1:])]
            for p, runs in groups.items() if any(len(s) > 1 for s in runs)}


def margin(pairs):
    observed, expectation, pages = Counter(), Counter(), {}
    for page, rows in pairs.items():
        upper = Counter(x.label for x, _ in rows)
        lower = Counter(y.label for _, y in rows)
        hits = Counter(x.label+y.label for x, y in rows)
        exp = {a+b: n*m/len(rows) for a, n in upper.items() for b, m in lower.items()}
        observed.update(hits)
        expectation.update(exp)
        pages[page] = (sum(hits[k] for k in TARGET), sum(exp.get(k, 0) for k in TARGET))
    return observed, expectation, pages


def shuffle_groups(runs, rng, strict):
    lengths = list(map(len, runs))
    if strict:
        shuffled = [list(seq) for seq in runs]
        for seq in shuffled:
            rng.shuffle(seq)
        return shuffled
    all_items = [x for seq in runs for x in seq]
    rng.shuffle(all_items)
    values = iter(all_items)
    return [[next(values) for _ in range(n)] for n in lengths]


def call(exchange, chain):
    if min(exchange, chain) >= .05:
        return "refuted"
    return "supported" if max(exchange, chain) < .05 else "mixed"


def quantile(xs, q):
    at = (len(xs)-1)*q
    i = floor(at)
    return xs[i]+(at-i)*(xs[i+1]-xs[i])


def bound_se(xs, q, rng):
    n = len(xs)
    i = floor((n-1)*q)
    frac = (n-1)*q-i
    values = []
    for _ in range(B):
        left = rng.gammavariate(i+1, 1)
        gap = rng.expovariate(1)
        scale = n/(left+gap+rng.gammavariate(n-i-1, 1))
        x, y = xs[int(left*scale)], xs[int((left+gap)*scale)]
        values.append(x+(y-x)*frac)
    return stdev(values)


def bootstrap(pages):
    rng = Random(737)
    values = list(pages.values())
    ratios = []
    for _ in range(B):
        a, b = map(sum, zip(*rng.choices(values, k=len(values))))
        if b:
            ratios.append(a/b)
    ratios.sort()
    rng = Random(1333)
    return (quantile(ratios, .025), quantile(ratios, .975),
            bound_se(ratios, .025, rng), bound_se(ratios, .975, rng), len(ratios))


def stats(obs, draws):
    n = len(draws)
    mu = fmean(draws)
    sd = stdev(draws)
    hits = sum(x >= obs for x in draws)
    p = (1+hits)/(n+1)
    v = sum((x-mu)**2 for x in draws)/n
    fourth = sum((x-mu)**4 for x in draws)/n
    sd_se = sqrt(max(0, fourth-v*v)/(4*n*v)) if v else 0
    return mu, sd, p, sd/sqrt(n), sd_se, sqrt(p*(1-p)/n), hits


def verify(mutate=False):
    toy = parse(["<f1r.1,@Ri> [y:o],d", "<f1r.2,+P0> a", "<f1r.3,+Cc> {o}<->d",
                 "<f1r.4,@Ro> a?.y", "<f1r.5,@Ro> q", "<f1r.6,@L0> s",
                 "<f1r.7,@Ri> ch", "<f2r.1,@Cc> sh"])
    check([x.label for x in toy] == ["y", "X", "o", "", "q", "s", "C", "H"], "parse")
    g = chains(toy, "primary")
    check(list(map(len, g["f1r"])) == [2, 2] and len(g["f2r"][0]) == 1, "chain breaks")
    check(not edges(chains(toy, "adjacent")), "adjacent")
    check(len(edges(chains(toy, "same_type"))["f1r"]) == 1, "type")
    check(len(edges(chains(toy, "starts_only"))["f1r"]) == 1, "continuation")
    co, ex, pages = margin(edges(g))
    check(co["yo"] == 1 and ex["yo"] == .5 and pages["f1r"] == (2-int(mutate), 1), "directed count")
    for strict in (True, False):
        sh = shuffle_groups([list("qyo"), list("Hs")], Random(7), strict)
        check(list(map(len, sh)) == [3, 2] and sorted(sum(sh, [])) == sorted("qyoHs"), "shuffle")
        if strict:
            check(set(sh[0]) == set("qyo"), "strict")
    check(stats(2, [1, 2, 3])[2] == .75 and quantile([1, 3], .25) == 1.5, "inclusive tail")
    check([call(.05, .05), call(0, .05), call(0, 0)] == ["refuted", "mixed", "supported"], "decision")


def cli(action=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--mutate", action="store_true")
    ap.add_argument("paths", nargs="*", type=Path)
    args = ap.parse_args()
    verify(args.mutate)
    if args.verify:
        print("fixtures passed")
    elif action and len(args.paths) == 2:
        action(*args.paths)
    else:
        ap.error("give DATA/ivtff and a new output directory or --verify")


def exchanges(pairs):
    rng = Random(737)
    targets = {a: {k[1] for k in TARGET if k[0] == a} for a in CLASSES}
    blocks = []
    fixed = 0
    for rows in pairs.values():
        y = [b.label for _, b in rows]
        need = [(j, targets[a.label]) for j, (a, _) in enumerate(rows) if targets[a.label]]
        if len(set(y)) == 1 or not need:
            fixed += sum(y[j] in t for j, t in need)
        else:
            blocks.append((y, need))
    draws = []
    for _ in range(N):
        count = fixed
        for labels, need in blocks:
            rng.shuffle(labels)
            for i, target in need:
                count += labels[i] in target
        draws.append(count)
    return draws


def chain_draws(groups, strict):
    rng = Random(737)
    target = set(TARGET)
    blocks = []
    for runs in groups.values():
        for group in ([[seq] for seq in runs] if strict else [runs]):
            labels, active = [], []
            for seq in group:
                active.extend(range(len(labels)+1, len(labels)+len(seq)))
                labels.extend(x.label for x in seq)
            if active:
                blocks.append((labels, active))
    draws = []
    for _ in range(N):
        count = 0
        for seq, indices in blocks:
            rng.shuffle(seq)
            for j in indices:
                count += seq[j-1]+seq[j] in target
        draws.append(count)
    return draws


def reference(units, names):
    openers = edges(chains(units, "openers"))
    return {"openers_ring": {k: v for k, v in openers.items() if k in names},
            "openers": openers, "labels": edges(chains(units, "labels"))}


def run(dl, out, classifier=classify, group=chains, refs=reference,
        exchange=exchanges, permuted=chain_draws, reader=parse, summarize=stats, interval_fn=bootstrap):
    out.mkdir(parents=True, exist_ok=False)
    files, inventory, units_out, page_rows, links = [], [], [], [], []
    scores, components, decisions = [], [], []
    for name in ("ZL3b", "IT2a"):
        path = dl/(name+"-n.txt")
        files.append((path.name, sha256(path.read_bytes()).hexdigest()))
        units = reader(path.read_text().splitlines(), classifier)
        rings = [u for u in units if u.kind in TYPES]
        names = list(dict.fromkeys(x.page for x in rings))
        groups = {mode: group(units, mode) for mode in VARIANTS}
        data = {mode: edges(g) for mode, g in groups.items()}
        primary = data["primary"]
        data.update(refs(units, primary))
        runs = [seq for page in groups["primary"].values() for seq in page]
        inventory.append((name, len(units), len(rings), len(names), sum(not x.label for x in rings),
                          sum(u.kind.startswith("R") and u.kind not in TYPES for u in units),
                          len(runs), sum(len(s) >= 2 for s in runs),
                          sum(map(len, primary.values())), len(primary),
                          *(sum(map(len, data[m].values())) for m in (*VARIANTS[1:], "openers_ring"))))
        for u in rings:
            units_out.append((name, u.page, u.num, u.source, u.marker, u.kind, u.label, len(tokens(u.text))))
        for page in names:
            counts = Counter(u.kind for u in rings if u.page == page)
            page_rows.append((name, page, *(counts[k] for k in TYPES), len(primary.get(page, []))))
        for mode in VARIANTS:
            for key, rows in data[mode].items():
                links.extend((name, mode, key, a.num, b.num, a.kind, b.kind, a.label, b.label)
                             for a, b in rows)
        save(out, "inventory.csv", "edition loci units pages unreadable radius chains multi pairs "
             "with_pairs adjacent same_type starts_only openers_ring", inventory)
        save(out, "pages.csv", "edition page Cc Ri Ro pairs", page_rows)
        save(out, "units.csv", "edition page locus source marker kind label words", units_out)
        print(inventory[-1], flush=True)
        prob = []
        for mode, pairs in data.items():
            obs, exp, pages = margin(pairs)
            for k in (*TARGET, *(l+l for l in CLASSES)):
                components.append((name, mode, k, obs[k], exp[k], obs[k]/exp[k] if exp[k] else ""))
            O, E = map(sum, zip(*pages.values()))
            counts = sum(map(len, pairs.values())), len(pairs), O, E, O/E
            interval = interval_fn(pages)
            sims = summarize(O, exchange(pairs))
            scores.append((name, mode, "exchange", *counts, *interval, *sims))
            if mode in VARIANTS:
                check(abs(sims[0]-E) <= 4*sims[3], "null expectation")
                for strict in ([False, True] if mode == "primary" else [False]):
                    other = summarize(O, permuted(groups[mode], strict))
                    scores.append((name, mode, "strict" if strict else "pooled",
                                   *counts, *interval, *other))
                    if mode == "primary" and not strict:
                        prob = [sims[2], other[2]]
        decisions.append((name, *prob, call(*prob)))
        print(decisions[-1], flush=True)
    save(out, "inputs.csv", "file sha256", files)
    save(out, "edges.csv", "edition mode page earlier later upper_type lower_type upper lower", links)
    save(out, "components.csv", "edition mode pair O E ratio", components)
    save(out, "scores.csv", "edition mode test pairs pages O E ratio low high se_low se_high "
         "valid mean sd p se_mean se_sd se_p hits", scores)
    save(out, "decision.csv", "edition exchange chain call", decisions)


if __name__ == "__main__":
    cli(run)
