"""Independent IVTFF paragraph-pair analysis. The default conventions are blind."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from math import comb, floor, sqrt
from pathlib import Path
from random import Random
import re
from statistics import median, fmean, stdev

N = 5000
FILES = ("ZL3b", "IT2a", "GC2a", "FG2a")
HEAD = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
UNIT = re.compile(r"c@\d{3};h|c[kptf]h|ch|sh|@\d{3};|[a-z?]")


def check(ok, msg):
    if not ok:
        raise SystemExit(msg)


def save(file, names, rows):
    with file.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(names.split())
        w.writerows(rows)


@dataclass
class Line:
    key: tuple
    source: int
    section: str
    mark: bool
    length: int
    tall: object
    drawing: bool
    adjacent: bool
    loc: str


def measure(raw):
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", raw)
    text = re.sub(r"<!.*?>|<@[^>]*>|[{}]", "", text)
    units = UNIT.findall(re.sub("<[^>]*>", ".", text))
    first = units[0] if units else "?"
    tall = None if first.startswith(("?", "@")) else int(
        first in ("k", "t", "p", "f", "ckh", "cth", "cph", "cfh") or first.startswith("c@"))
    return len(units), tall


def parse(lines):
    pages, previous, langs = defaultdict(list), {}, {}
    for source, raw in enumerate(lines, 1):
        h = HEAD.match(raw)
        if h:
            langs[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L", "-")
        row = LOCUS.match(raw)
        if not row:
            continue
        page, line, loc, kind, text = row.groups()
        prev = previous.get(page, "")
        previous[page] = kind
        if not kind.startswith("P"):
            continue
        pair = bool(pages[page]) and (loc == "*" or loc == "+" and prev.startswith("P")
                                       or loc == "=" and prev.startswith("L"))
        length, tall = measure(text)
        pages[page].append(Line((page, int(line)), source, langs[page], "<%>" in text,
                                length, tall, "<->" in text or "<~>" in text, pair, loc+kind))
    return dict(pages)


def reference(lines, marks, omit_last):
    return [x.length for j, x in enumerate(lines)
            if (j+1 == len(lines) and not omit_last) or
            (j+1 < len(lines) and not (lines[j+1].adjacent and lines[j+1].key in marks))]


def prepare(pages, marks, section="All", cutoff=.8, omit_last=False, no_draw=False,
            ref_fn=reference, integer_cut=False):
    facts, ledger, pairs = Counter(), [], {}
    for page, lines in pages.items():
        if section != "All" and lines[0].section != section:
            continue
        ref = ref_fn(lines, marks, omit_last)
        mid = median(ref) if len(ref) >= 3 else None
        facts["few"] += mid is None
        facts["same"] += len(lines)-1
        for i, x in enumerate(lines):
            mark = x.key in marks
            facts["lines"] += 1
            facts["marked" if mark else "unmarked"] += 1
            facts["mg" if mark else "ug"] += x.tall == 1
            if not x.adjacent:
                continue
            above = lines[i-1]
            facts["pairs"] += 1
            facts["starts"] += mark
            facts["unknown"] += mark and x.tall is None
            if mid is None or (no_draw and above.drawing):
                continue
            short = (100*above.length < round(100*cutoff)*mid if integer_cut
                     else above.length < cutoff*mid)
            ledger.append((*x.key, x.source, above.source, above.length, len(ref), mid,
                           int(short), int(mark), x.tall))
            if x.tall is not None:
                pairs[x.key] = (int(short), x.tall, int(mark))
    return facts, ledger, pairs


def difference(counts):
    a, b, c, d = counts
    return a/b - c/d if b and d else None


def call(d, high, p):
    if d is None:
        return "undecided"
    if d >= .1 and p < .01:
        return "leaning"
    return "not leaning" if high < .1 else "undecided"


def joint(labels):
    return labels[0] if labels[0] == labels[1] else "undecided"


def percentile(xs, p):
    at = (len(xs)-1)*p
    i = floor(at)
    return xs[i]+(at-i)*(xs[i+1]-xs[i])


def mc_bound(xs, p, rng):
    # Two consecutive order statistics of a bootstrap from the empirical CDF.
    n = len(xs)
    at = (n-1)*p
    i = floor(at)
    values = []
    for _ in range(N):
        a, b, c = rng.gammavariate(i+1, 1), rng.expovariate(1), rng.gammavariate(n-i-1, 1)
        factor = n/(a+b+c)
        left, right = xs[int(a*factor)], xs[int((a+b)*factor)]
        values.append(left+(at-i)*(right-left))
    return 3*stdev(values)


def hyper(pages):
    distribution = [1.]
    for a, b, c, d in pages:
        if not b:
            continue
        if not d or not a+c or a+c == b+d:
            distribution = [0.]*a+distribution
            continue
        denom = comb(b+d, b)
        updated = [0.]*(len(distribution)+b)
        for k in range(max(0, a+c-d), min(a+c, b)+1):
            mass = comb(a+c, k)*comb(b+d-a-c, b-k)/denom
            for j, value in enumerate(distribution):
                updated[k+j] += mass*value
        distribution = updated
    check(abs(sum(distribution)-1) < 1e-10, "probability mass")
    return sum(distribution[sum(row[0] for row in pages):])


def simulate(pages, shuffle=False):
    rng = Random(638)
    fixed = 0
    variable = []
    for a, b, c, d in pages:
        if not b or not d or a+c in (0, b+d):
            fixed += a
        else:
            variable.append(([1]*(a+c)+[0]*(b+d-a-c), b))
    samples = []
    for _ in range(N):
        hits = fixed
        for population, width in variable:
            if shuffle:
                rng.shuffle(population)
                hits += sum(population[:width])
            else:
                hits += sum(rng.sample(population, width))
        samples.append(hits)
    rng = Random(638)
    boots = []
    for _ in range(N):
        trial = rng.choices(pages, k=len(pages))
        value = difference(tuple(map(sum, zip(*trial))))
        if value is not None:
            boots.append(value)
    return samples, sorted(boots)


def estimate(pairs, order, simulator=simulate):
    by = defaultdict(lambda: [0, 0, 0, 0])
    for (page, _), (short, tall, marked) in pairs.items():
        if marked:
            by[page][2*short] += tall
            by[page][2*short+1] += 1
    pages = [by[p] for p in order if p in by]
    a, b, c, d = totals = tuple(map(sum, zip(*pages)))
    obs = difference(totals)
    draws, boots = simulator(pages)
    p = (1+sum(k >= a for k in draws))/(1+N)
    exact = hyper(pages)
    gaps = [k/b-(a+c-k)/d for k in draws]
    lo, hi = (percentile(boots, q) for q in (.025, .975))
    rng = Random(1322)
    tol = [mc_bound(boots, q, rng) for q in (.025, .975)]
    return (*totals, obs, lo, hi, p, fmean(gaps), call(obs, hi, p), exact, *tol,
            3*sqrt(p*(1-p)/N), 3*stdev(gaps)/sqrt(N), N-len(boots))


def verify(mutate=False):
    toy = ["<f1r> <! $L=A>", "<f1r.1,@P0> k.t", "<f1r.2,=Pt> <%>p",
           "<f1r.3,*P0> <%>ckh", "<f1r.4,+L0> a", "<f1r.5,+P0> o",
           "<f1r.6,@P0> a", "<f1r.7,=L0> a", "<f1r.8,=P0> <%>?r",
           "<f2r> <! $L=B>", "<f2r.1,+P0> <%>ch"]
    pages = parse(toy)
    lines = pages["f1r"]
    check([v.adjacent for v in lines] == [False, False, True, False, False, True], "adjacency")
    check(not pages["f2r"][0].adjacent and not lines[0].mark, "page and block")
    check(measure("<%>c@132;h.<->ch.[sh:or].?.@111;") == (5, 1), "compound")
    check(measure("@132;.t") == (2, None), "unknown")
    marks = {x.key for x in lines if x.mark}
    check(reference(lines, marks, False) == [2, 1, 1, 2], "reference")
    seq = parse(["<f1r> <! $L=A>", "<f1r.1,@P0> aaaa", "<f1r.2,+P0> <%>taaaa",
                 "<f1r.3,+P0> aaaaa", "<f1r.4,+P0> aaaaa"])
    pair = prepare(seq, {("f1r", 2)})[2]["f1r", 2]
    check(pair == (int(mutate), 1, 1), "strict cutoff")
    check(abs(hyper([(1, 1, 0, 1)]*2)-.25) < 1e-12, "exact tail")
    check(difference((2, 2, 1, 2)) == .5 and difference((0, 0, 1, 1)) is None, "D")
    check(call(.1, .2, .009) == "leaning" and call(.1, .2, .01) == "undecided"
          and call(0, .099, .8) == "not leaning" and call(0, .1, 1) == "undecided", "call")
    check(joint(["undecided", "not leaning"]) == "undecided", "joint")
    check(percentile([0, 1], .25) == .25, "interpolation")


FACTS = "lines marked mg unmarked ug same pairs starts unknown few"
SCORES = "sample full_g full_n short_g short_n D low high p mean call exact tol_low tol_high tol_p tol_mean skipped"


def run(dl, out, fit=estimate, prep=prepare, reader=parse):
    out.mkdir(parents=True, exist_ok=False)
    inputs, pages, marks = [], {}, {}
    for name in FILES:
        path = dl/(name+"-n.txt")
        inputs.append((path.name, sha256(path.read_bytes()).hexdigest()))
        pages[name] = reader(path.read_text().splitlines())
        marks[name] = {x.key for lines in pages[name].values() for x in lines if x.mark}
    save(out/"inputs.csv", "file sha256", inputs)
    facts, scores, lines, matrix, agreement = [], [], [], [], []
    for name in FILES[:2]:
        pg, ma = pages[name], marks[name]
        counts, ledger, pairs = prep(pg, ma)
        facts.append((name, *(counts[k] for k in FACTS.split())))
        lines.extend((name, *row) for row in ledger)
        for short in (1, 0):
            for tall in (1, 0):
                events = [x[2] for x in pairs.values() if x[:2] == (short, tall)]
                matrix.append((name, short, tall, len(events), sum(events)))
        if name == "ZL3b":
            for n in (2, 1, 0):
                part = [v for k, v in pairs.items() if v[2]+int(k in marks["IT2a"]) == n]
                agreement.append((n, len(part), sum(v[1] for v in part),
                                  sum(1-v[0] for v in part), sum(v[1]*(1-v[0]) for v in part)))
        scores.append((name, *fit(pairs, pg)))
        for label, args in (("A", dict(section="A")), ("B", dict(section="B")),
                            ("70", dict(cutoff=.7)), ("90", dict(cutoff=.9)),
                            ("last", dict(omit_last=True)), ("drawing", dict(no_draw=True))):
            scores.append((name+"_"+label, *fit(prep(pg, ma, **args)[2], pg)))
    for name in FILES[1:]:
        pg = pages["ZL3b"]
        scores.append(("from_"+name, *fit(prep(pg, marks[name])[2], pg)))
    save(out/"facts.csv", "edition "+FACTS, facts)
    save(out/"pairs.csv", "edition page line lower_src upper_src length ref_n median short mark gallows", lines)
    save(out/"matrix.csv", "edition short tall lines marked", matrix)
    save(out/"agreement.csv", "marks lines gallows full full_gallows", agreement)
    save(out/"scores.csv", SCORES, scores)
    verdict = joint([row[10] for row in scores if row[0] in FILES[:2]])
    save(out/"decision.csv", "call overlap", [(verdict, len(marks["ZL3b"] & marks["IT2a"]))])
    print(verdict)


def cli(action):
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--mutate", action="store_true")
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()
    verify(args.mutate)
    if args.verify:
        print("fixtures passed")
    elif len(args.paths) == 2:
        action(*args.paths)
    else:
        parser.error("supply DATA/ivtff and a new directory, or --verify")


if __name__ == "__main__":
    cli(run)
