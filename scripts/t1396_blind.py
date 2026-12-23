"""Blind recount using physical folio identities and paragraph endpoints."""
import argparse
import csv
import hashlib
import math
import re
from collections import Counter
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
FIELDS = "layout left right left_words right_words eligible orientation physical group JS"


def require(truth, message):
    if not truth:
        raise SystemExit(message)


def write(out, name, fields, rows):
    out.mkdir(parents=True, exist_ok=True)
    with (out/(name+".csv")).open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def parse(text):
    pages = {}
    meta = {}
    ended = False
    for line in text.splitlines():
        header = re.match(r"<(f\d+[rv]\d*)>", line)
        if header:
            meta[header[1]] = dict(re.findall(r"\$(\w)=(\w+)", line)).get("L")
        m = re.match(r"<(f\d+[rv]\d*)\.\d+,([@+*=~&/!]?)P\w*>\s*(.*)", line)
        if not m or meta.get(m[1]) not in ("A", "B"):
            continue
        page, tag, body = m.groups()
        raw = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", body)
        raw = re.sub(r"<[^>]*>|[{}]", "", re.sub(r"<[-~]>", ".", raw))
        words = [w for w in re.split(r"[.,]", raw) if re.fullmatch("[a-z]+", w)]
        if not words:
            continue
        paras = pages.setdefault((meta[page], page), [])
        if not paras or ended or tag == "@" or "<%>" in body:
            paras.append([])
        paras[-1].extend(words)
        ended = "<$>" in body
    return pages


def classify(a, b):
    m, n = [re.fullmatch(r"f(\d+)([rv])\d*", page) for page in (a, b)]
    orient = m[2]+n[2]
    gap = int(n[1])-int(m[1])
    group = "leaf" if (orient, gap) == ("rv", 0) else "opening" if (orient, gap) == ("vr", 1) else "other"
    return orient, group


def entropy(probs):
    return -math.fsum(p*math.log2(p) for p in probs if p)


def divergence(a, b):
    x, y = Counter(a), Counter(b)
    p = {w: k/len(a) for w, k in x.items()}
    q = {w: k/len(b) for w, k in y.items()}
    mix = ((p.get(w, 0)+q.get(w, 0))/2 for w in x.keys() | y.keys())
    return entropy(mix)-(entropy(p.values())+entropy(q.values()))/2


def mean(xs):
    return math.fsum(xs)/len(xs)


def permute(leaf, opening, draws):
    rng = Random(1396)
    n = len(leaf)
    pool = leaf+opening
    observed = abs(mean(leaf)-mean(opening))
    hits = 0
    for _ in range(draws):
        shuffled = rng.sample(pool, len(pool))
        hits += abs(mean(shuffled[:n])-mean(shuffled[n:])) >= observed
    return hits, (hits+1)/(draws+1)


def candidates(pages, lg):
    selected = [(p, paras) for (lang, p), paras in pages.items() if lang == lg]
    for (a, left), (b, right) in zip(selected, selected[1:]):
        x, y = left[-1], right[0]
        orient, physical = classify(a, b)
        ok = min(len(x), len(y)) >= 20
        yield (lg, a, b, len(x), len(y), int(ok), orient, physical,
               physical if ok else "short", divergence(x, y) if ok else "")


def run(data, out):
    raw = (data/"ZL3b-n.txt").read_bytes()
    write(out, "input", "file sha256", [("ZL3b-n.txt", hashlib.sha256(raw).hexdigest())])
    pages = parse(raw.decode("utf-8"))
    turns, summary = [], []
    for lg in "AB":
        rows = list(candidates(pages, lg))
        turns.extend(rows)
        pool = [r[-1] for r in rows if r[5]]
        a, b = [[r[-1] for r in rows if r[-2] == g] for g in ("leaf", "opening")]
        hits, p = permute(a, b, 1000)
        summary.append((lg, len(pool), mean(pool), len(a), mean(a), len(b), mean(b), 1000, hits, p))
        print(*summary[-1])
    write(out, "turns", FIELDS, turns)
    write(out, "summary", "layout pool pool_JS leaf leaf_JS opening opening_JS draws hits p", summary)


def verify(mutate):
    toy = ("<f1r> <! $L=A>\n<f1r.1,@P0> <%>{a},[b:c].?<$>\n"
           "<f1r.2,+P0> x.y\n<f1v> <! $L=A>\n<f1v.1,@P0> z")
    require(parse(toy)["A","f1r"] == [["a","b"],["x","y"]], "endpoint parser")
    require(divergence("aaa", "bbb") == 1 and divergence("aa", "aaa") == 0, "JS limits")
    require(abs(divergence("a", "ab")-.31127812445913283) < 1e-12, "equal weight")
    require(permute([.5], [.5], 20) == (20, 1.0), "include ties")
    require(classify("f8r", "f8v2")[1] == "leaf", "same folio")
    require(classify("f8v", "f10r")[1] == ("opening" if mutate else "other"), "missing leaf")
    sample = {("A","f1r"): [["x"]*25, ["x"]*19], ("A","f1v"): [["x"]*20]}
    require(next(candidates(sample, "A"))[-2] == "short", "short boundary")


def cli(main, check):
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--mutate", action="store_true")
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()
    check(args.mutate)
    if args.verify:
        print("fixtures passed")
    elif len(args.paths) == 2:
        main(*args.paths)
    else:
        parser.error("supply IVTFF and output directories")


if __name__ == "__main__":
    cli(run, verify)
