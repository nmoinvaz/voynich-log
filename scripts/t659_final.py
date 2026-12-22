"""Paired agreement on original word endings and the restricted T375 excess."""
from collections import defaultdict
from math import isclose
from pathlib import Path
from random import Random
from statistics import mean, pstdev
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t654_endpoints as ends
from t654_endpoints import gc, row, table, old
import t621_forms as extended
import t375_final_forms as forms

glyphs = gc.shares.old.vx.glyphs


def read(path, mapping=None):
    headers, loci = gc.iv.read(path)
    data = {}
    for loc in loci:
        if not loc["ltype"].startswith("P"):
            continue
        key = (loc["page"], loc["num"])
        if key in data:
            raise ValueError("duplicate paragraph line")
        text = [gc.iv.eva_word(tok, mapping) if mapping else "".join(tok) for tok in loc["toks"]]
        data[key] = tuple(w if old.opening(w) else None for w in text)
    return headers, data


def finals(data):
    return {k: tuple(glyphs(w)[-1] if w else None for w in words) for k, words in data.items()}


def compare(stream, left=False):
    # Put the last word in the first column of the T653 gap calculation.
    return {k: {0: both[1], 1: both[0]} for k, both in ends.compare(stream, stream, left).items()}


def joins(triple):
    separate, joined = [], []
    for words in triple:
        pair = words[-2] + words[-1] if len(words) >= 2 and words[-2] else None
        joined.append(pair)
        separate.append({words[-1], pair} - {None})
    return all(joined), all(joined) and len(set(joined)) == 1, bool(set.intersection(*separate))


def fixture(mutation):
    words = {1: ("tch", "okm"), 2: ("ach", "in", "om"), 3: ("tch", None)}
    f = finals(words)
    if f[1] != ("ch", "m"):
        raise ValueError("compound ending failed")
    stream = {("p", 1): (f[1], f[2], f[1]), ("p", 2): (f[1], f[1], f[3])}
    if compare(stream, mutation == "left") != {("p", 1): {0: True, 1: True}}:
        raise ValueError("right alignment failed")
    split = (("a", "bm"), ("ab", "m"), ("a", "bm"))
    if mutation == "join":
        split = (("a", "bm"), ("ab", "n"), ("a", "bm"))
    if (joins(split) != (True, True, True)
            or joins((("a", "bm"), ("abm",), ("ab", "m"))) != (False, False, True)
            or joins(((None, "m"), ("abm",), ("a", "bm"))) != (False, False, False)):
        raise ValueError("suffix fixture failed")


def controls(zl, language, mutation):
    valid = {k: w for k, w in zl.items() if w and w[0] and w[-1]}
    stream = {k: (w, w, w) for k, w in valid.items()}
    if mutation == "self":
        k = next(iter(valid))
        a = valid[k]
        stream[k] = (a, a, (*a[:-1], "error"))
    a, n, b, m = old.aggregate(compare(stream)).sum(0)
    if a != n or b != m or n != len(valid):
        raise ValueError("ZL self-agreement failed")
    rng = Random(659)
    last = [(k, len(w)-1) for k, w in valid.items()]
    positions = [(k, i) for k, w in valid.items() for i, g in enumerate(w) if g]
    pools = {lg: [w[-1] for k, w in valid.items() if language[k] == lg] for lg in "AB"}
    alternatives = {(lg, g): [h for h in values if h != g]
                    for lg, values in pools.items() for g in set(values)}
    draws = [[], []]
    for _ in range(20):
        for j, ids in enumerate((last, positions)):
            copy = {k: list(w) for k, w in valid.items()}
            for k, i in rng.sample(ids, (len(ids)+10)//20):
                if j == 0 and mutation == "plant":
                    continue
                lg = language[k]
                copy[k][i] = rng.choice(alternatives.get((lg, copy[k][i]), pools[lg]))
            stream = {k: (w, w, copy[k]) for k, w in valid.items()}
            draws[j].append(old.gap(old.aggregate(compare(stream)).sum(0)))
    hit = sum(x <= -4 for x in draws[0])
    clean = sum(abs(x) < 2 for x in draws[1])
    table("ZL controls in points", "Replacement Trials Minimum Maximum Passes")
    row("None", 1, 0, 0, f"{a}/{n} and {b}/{m}")
    for label, values, passes in zip(("Last", "All"), draws, (hit, clean)):
        row(label, 20, f"{min(values):+.3f}", f"{max(values):+.3f}", passes)
    if hit != 20 or clean < 18:
        raise SystemExit("replacement controls failed")


def m_only(tokens, draws):
    # Each head keeps its number of in-line and line-final positions under the shuffle.
    size = len({g for _, g, _ in tokens})
    groups = defaultdict(list)
    for h, g, p in tokens:
        groups[h].append((g, p))
    rng = Random(375)
    sample = []
    denom = 0
    for group in groups.values():
        positions = [p for g, p in group]
        inner, line = positions.count("in"), positions.count("line")
        ix = [i for i, (g, p) in enumerate(group) if g == "m"]
        if inner and line:
            denom += line
        # Heads without a contrast still consume the same random draws as T375.
        if len(group) > 1:
            weight = line/(inner + forms.ALPHA*size) if inner and line else 0
            sample.append((positions, ix, weight))

    def contrast(shuffle):
        value = 0.
        for pos, ix, weight in sample:
            if shuffle:
                pos = pos.copy()
                rng.shuffle(pos)
            if weight and ix:
                for i in ix:
                    value += (pos[i] == "line") - weight*(pos[i] == "in")
        return value/denom

    # The smoothing numerator's constant cancels on centering.
    observed = contrast(False)
    null = [contrast(True) for _ in range(draws)]
    excess = observed - mean(null)
    return denom, excess, excess/pstdev(null)


def arithmetic(mutation):
    toy = [(h, g, p) for h in ("aa", "ab", "ac")
           for g, p in (("m", "line"), ("r", "in"), ("m", "gap"), ("l", "in"), ("y", "line"))]
    check = forms.side(toy, Random(375), 40)
    n, diff, z = m_only(toy, 40)
    if mutation == "center":
        diff += .001
    if (n != check["ex"]["line"][1] or not isclose(diff, check["ex"]["line"][0]["m"], abs_tol=1e-12)
            or not isclose(z, check["z"]["line"]["m"], abs_tol=1e-12)):
        raise ValueError("centered excess fixture failed")


def keyed(path):
    result = {}
    header = ""
    for raw in path.read_text().splitlines():
        if gc.iv.HEAD.match(raw):
            header = raw
        elif match := gc.iv.LOCUS.match(raw):
            entry = extended.read([header, raw], rare=False)
            if entry:
                result[match[1], int(match[2])] = entry[0]
    if list(result.values()) != forms.lines(path):
        raise ValueError(f"{path.name} T328 locus map differs")
    return result


def excess(paths, agreed):
    table("T375 centered line-final m", "Sample Reading Lines Scored Excess z F391 Change Within-20%")
    data = {name: keyed(path) for name, path in paths.items()}
    for label in ("Original", "Unanimous"):
        for name, baseline, score in (("ZL3b", .142, 36.2), ("IT2a", .152, 33.9)):
            lines = [v for k, v in data[name].items() if label == "Original" or k in agreed]
            if label == "Unanimous" and len(lines) != len(agreed):
                raise ValueError("missing unanimous T328 line")
            n, value, z = m_only(forms.tokens(lines, "end"), forms.NPERM)
            change = value/baseline-1
            if label == "Original" and (round(value, 3), round(z, 1)) != (baseline, score):
                raise ValueError(f"{name} F391 mismatch {value} {z}")
            row(label, name, len(lines), n, f"{value:+.5f}", f"{z:.2f}", f"{baseline:+.3f}",
                f"{change:+.2%}", "yes" if abs(change) <= .2 else "no")
            sys.stdout.flush()


def main(repo, dl, mutation):
    gc.shares.old.vx.setup(repo, dl)
    fixture(mutation)
    arithmetic(mutation)
    paths = {name: repo / f"voynich_20261028/data/{name}-n.txt" for name in ("ZL3b", "IT2a")}
    headers, raw = read(paths["ZL3b"])
    zl = {k: w for k, w in raw.items() if headers[k[0]].get("L") in ("A", "B")}
    language = {k: headers[k[0]]["L"] for k in zl}
    print("# T659 · Agreement on word-final glyphs")
    controls(finals(zl), language, mutation)
    conversion = gc.mapping.tables()["GC"]
    gc.fixture(conversion)
    data = [zl, read(paths["IT2a"])[1], read(dl / "ivtff/GC2a-n.txt", conversion)[1]]
    words = {k: tuple(d.get(k) for d in data) for k in zl}
    readable = {k: w for k, w in words.items() if ends.readable(w, -1)}
    initials = {k: tuple(tuple(old.opening(x) if x else None for x in w) for w in triple)
                for k, triple in readable.items()}
    check = old.aggregate(ends.compare(initials, initials)).sum(0)
    if tuple(check) != (1765+1873, 1782+1905, 1749+1476, 1782+1905):
        raise ValueError("T654 inventory or initial count differs")
    print("\nT654 first-glyph counts and paired inventory reproduced.")
    glyph = [finals(d) for d in data]
    stream = {k: tuple(d[k] for d in glyph) for k in readable}
    paired = compare(stream)
    agreed = {k for k, triple in stream.items() if len({w[-1] for w in triple}) == 1}
    table("Paired word-final glyph agreement", "Section Pages Lines Single Last Last-% First First-% Gap Low High Verdict")
    for lg in ("A", "B", "AB"):
        subset = {k: v for k, v in paired.items() if language[k] in lg}
        single = sum(any(len(w) == 1 for w in stream[k]) for k in subset)
        pages, (a, n, b, m), diff, lo, hi, verdict = old.bootstrap(subset)
        row(lg, pages, n, single, a, f"{a/n:.3%}", b, f"{b/m:.3%}", f"{diff:+.3f}", f"{lo:+.3f}",
            f"{hi:+.3f}", verdict)
    table("All readable last words", "Section Inventory Readable Unanimous Agreement m Share Any-m m-agreement")
    for lg in ("A", "B", "AB"):
        keys = [k for k in readable if language[k] in lg]
        seen = [k for k in keys if any(w[-1] == "m" for w in stream[k])]
        same = len(agreed.intersection(keys))
        count = len(agreed.intersection(seen))
        row(lg, sum(x in lg for x in language.values()), len(keys), same, f"{same/len(keys):.3%}",
            count, f"{count/same:.3%}", len(seen), f"{count/len(seen):.3%}")
    table("Final-word disagreement", "Section Discrepant Joinable Joined Joined/all Flexible Flexible/all")
    for lg in ("A", "B", "AB"):
        results = [joins(t) for k, t in readable.items() if language[k] in lg and len({w[-1] for w in t}) > 1]
        n = len(results)
        possible, strict, flexible = map(sum, zip(*results))
        row(lg, n, possible, strict, f"{strict/n:.3%}", flexible, f"{flexible/n:.3%}")
    sys.stdout.flush()
    excess(paths, agreed)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]),
         next((s.split("=")[1] for s in sys.argv if s.startswith("--mutate=")), ""))
