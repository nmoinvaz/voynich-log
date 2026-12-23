"""Rebuild paragraph endpoints and the reviewed label randomization."""
from collections import defaultdict
from pathlib import Path
from random import Random
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1396_blind import classify, cli, divergence, mean, require, write

DRAWS = 1000


def transcript(text, keep):
    header = {}
    paragraphs = defaultdict(list)
    for line in text.splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*?)>", line)
        if h:
            header[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L", "")
            continue
        match = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", line)
        if not match:
            continue
        page, number, mark, body = match.groups()
        if header.get(page) not in ("A", "B"):
            continue
        raw = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", body)
        initial = mark == "@" or "<%>" in raw
        raw = re.sub(r"<[^>]*>", "", raw.replace("<->", "."))
        raw = re.sub(r"\{([^}]*)\}", r"\1" if keep else "", raw)
        words = [w for w in re.split("[.,]", raw) if re.fullmatch("[a-z]+", w)]
        if not words:
            continue
        if initial or not paragraphs[page]:
            paragraphs[page].append((number, []))
        paragraphs[page][-1][1].extend(words)
    return header, paragraphs


def label(left, right):
    if left[-1] == "r" and right == left[:-1]+"v":
        return "leaf"
    if left[-1] == "v" and right[-1] == "r":
        return "opening"
    return "other"


def pick(paras, last, promote):
    seq = list(reversed(paras)) if last else paras
    for number, words in seq if promote else seq[:1]:
        if len(words) >= 20:
            return number, words
    return "", []


def compare(headers, paras, lang, *, bridge=False, promote=True, strict=False):
    order = [p for p, lg in headers.items() if not bridge or lg == lang]
    for a, b in zip(order, order[1:]):
        if headers[a] != lang or headers[b] != lang:
            continue
        left, right = paras.get(a, []), paras.get(b, [])
        i, x = pick(left, True, promote)
        j, y = pick(right, False, promote)
        ok = bool(x and y)
        orient, physical = classify(a, b)
        group = (physical if strict else label(a, b)) if ok else "short"
        yield (lang, a, b, i, j, len(x), len(y), int(ok), orient, physical, group,
               divergence(x, y) if ok else "",
               int(ok and left[-1][0] != i), int(ok and right[0][0] != j))


def permutation(a, b, n):
    rng = Random(4)
    delta = mean(a)-mean(b)
    totals = a+b
    order = list(range(len(totals)))
    draws = []
    for draw in range(1, n+1):
        rng.shuffle(order)
        left = [totals[i] for i in order[:len(a)]]
        right = [totals[i] for i in order[len(a):]]
        diff = mean(left)-mean(right)
        draws.append((draw, diff, int(abs(diff) >= abs(delta))))
    hits = sum(d[-1] for d in draws)
    return delta, hits, (hits+1)/(n+1), draws


def groups(rows):
    return [[r[11] for r in rows if r[10] == key] for key in ("leaf", "opening")]


def run(data, out):
    text = (data/"ZL3b-n.txt").read_text(encoding="utf-8")
    comparison = []
    for loader in ("keep", "discard"):
        headers, paras = transcript(text, loader == "keep")
        summary, turns, samples, endpoints = [], [], [], []
        for page, lg in headers.items():
            for pos, (num, words) in enumerate(paras.get(page, []), 1):
                endpoints.append((lg, page, pos, num, len(words), int(len(words) >= 20)))
        for lg in "AB":
            for name, params in (("review", {}), ("literal_boundaries", {"promote":False}),
                                 ("layout_first", {"bridge":True}), ("physical", {"strict":True})):
                rows = list(compare(headers, paras, lg, **params))
                pool = [r[11] for r in rows if r[7]]
                leaf, op = groups(rows)
                stats = (len(pool), mean(pool), len(leaf), mean(leaf), len(op), mean(op))
                comparison.append((loader, lg, name, *stats))
                if name == "review":
                    turns.extend(rows)
                    diff, hits, p, draws = permutation(leaf, op, DRAWS)
                    samples.extend((lg, *draw) for draw in draws)
                    summary.append((lg, *stats, diff, DRAWS, hits, p))
                    print(loader, *summary[-1])
        write(out/loader, "paragraphs", "layout page index start_locus words eligible", endpoints)
        write(out/loader, "turns", "layout left right left_locus right_locus left_words right_words "
              "eligible orientation physical group JS earlier_left later_right", turns)
        write(out/loader, "permutations", "layout draw difference extreme", samples)
        write(out/loader, "summary", "layout pool pool_JS leaf leaf_JS opening opening_JS delta draws hits p", summary)
    write(out, "conventions", "loader layout rule pool pool_JS leaf leaf_JS opening opening_JS", comparison)


def verify(mutate):
    raw = ("<f1r> <! $L=A>\n<f1r.1,@P0> {a}b,[x:y].?.p<~>o<$>\n"
           "<f1r.2,+P0> t\n<f1r.3,*P0> <%>z")
    require(transcript(raw, True)[1]["f1r"][0][1] == ["ab","x","po","t"], "cuts")
    require(transcript(raw, False)[1]["f1r"][0][1][0] == "b", "discard")
    pages = {"f1r":[("1",["aa"]*20),("2",["b"]*19)],
             "f1v":[("1",["b"]*15),("3",["aa"]*20)], "f3r":[("1",["b"]*20)]}
    header = {"f1r":"A", "f1v":"A", "f2r":"B", "f3r":"A"}
    rows = list(compare(header, pages, "A"))
    require(len(rows) == 1 and rows[0][-4:] == ("leaf",0.,1,1), "endpoint selection")
    require(label("f8v1", "f9r") == "other", "suffix")
    require(label("f8v", "f10r") == ("other" if mutate else "opening"), "header adjacency")
    require(permutation([1., .5], [.5, 1.], 12)[1:3] == (12, 1.), "tail ties")


if __name__ == "__main__":
    cli(run, verify)
