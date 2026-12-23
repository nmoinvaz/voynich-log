"""Compare nonherbal partner leaves to equally distant pairs in the same quire."""
import csv
import hashlib
from collections import Counter, defaultdict
from itertools import combinations
from math import fsum, sqrt
from pathlib import Path
from random import Random
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t442_ivtff as iv

PINS = {"ZL3b": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
        "IT2a": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"}
N = 20000


def check(ok, why):
    if not ok:
        raise ValueError(why)


def write(folder, name, header, rows):
    with (folder / name).open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def leaves(meta):
    herbal = {v["Q"] for v in meta.values() if v.get("I") == "H"}
    by = defaultdict(list)
    for page, v in meta.items():
        if v["Q"] not in herbal:
            by[v["Q"], v["F"]].append(page)
    rank = Counter()
    last = Counter()
    for (q, f), panels in sorted(by.items()):
        codes = [re.fullmatch(r"f(\d+)([rv])\d?", p) for p in panels]
        ids = {int(m[1]) for m in codes}
        sheets = {int(meta[p]["B"]) for p in panels}
        check(len(ids) == len(sheets) == 1, "inconsistent leaf")
        i, b = ids.pop(), sheets.pop()
        check(i > last[q] and min(ord(f)-96, 123-ord(f)) == b, f"sheet {i}")
        last[q] = i
        rank[q] += 1
        reason = ""
        if {m[2] for m in codes} != {"r", "v"}:
            reason = "missing side"
        elif any(meta[p].get("I", "") in ("", "H", "X") for p in panels):
            reason = "unknown or herbal illustration"
        tags = {k: {meta[p].get(k, "") for p in panels} for k in "HL"}
        hand, lang = (next(iter(tags[k])) if len(tags[k]) == 1 else "" for k in "HL")
        if not reason and (hand not in list("12345") or lang not in ("A", "B")):
            reason = "unknown or mixed hand/language"
        yield i, (q, rank[q], hand, lang, b), f, panels, reason


def paragraphs(loci):
    words = defaultdict(list)
    for item in loci:
        if item["ltype"].startswith("P"):
            for token in item["toks"]:
                w = "".join(token)
                if re.fullmatch("[a-z]+", w):
                    words[item["page"]].append(w)
    return words


def sides(panels, tokens):
    return tuple([w for p in panels if side in p for w in tokens[p]] for side in "rv")


def strata(info):
    groups = defaultdict(lambda: ([], []))
    for i, j in combinations(sorted(info), 2):
        q, r, h, lang, b = info[i]
        z, s, k, other, c = info[j]
        if (q, h, lang) == (z, k, other):
            groups[q, s-r, h, lang][int(b != c)].append((i, j))
    return dict(sorted(groups.items()))


def plant(words, targets, seed):
    rng = Random(seed)
    result = {i: ws.copy() for i, ws in words.items()}
    changes = draws = 0
    for a, b in sorted(targets):
        if rng.randrange(2):
            a, b = b, a
        n = (len(words[a])+10)//20
        for position in rng.sample(range(len(words[a])), n):
            value = rng.choice(words[b])
            changes += value != result[a][position]
            result[a][position] = value
        draws += n
    return result, draws, changes


def cosine(a, b):
    dot = sum(n*b[w] for w, n in a.items())
    return dot / sqrt(sum(n*n for n in a.values()) * sum(n*n for n in b.values()))


def test(words, groups, seed, n=N):
    bags = {i: Counter(v) for i, v in words.items()}
    values, pools = [], []
    for targets, controls in groups.values():
        if not targets or not controls:
            continue
        pool = [cosine(bags[a], bags[b]) for a, b in controls]
        avg = fsum(pool)/len(pool)
        for i, j in targets:
            values.append(cosine(bags[i], bags[j])-avg)
            pools.append([x-avg for x in pool])
    check(pools, "no matched pairs")
    d = fsum(values)/len(pools)
    rng = Random(seed)
    upper = lower = 0
    for _ in range(n):
        pseudo = fsum(rng.choice(pool) for pool in pools)/len(pools)
        upper += pseudo >= d
        lower += pseudo <= d
    return d, upper, lower, (1+upper)/(n+1), (1+lower)/(n+1)


def verdict(outcomes):
    if all(d > 0 and up < .01 for d, up in outcomes):
        return "supported"
    if all(d <= 0 and up > .5 for d, up in outcomes):
        return "refuted"
    return "undecided"


def fixtures():
    meta = {}
    for i, f in enumerate("abcxyz", 1):
        for side in ("r", "v"):
            meta[f"f{i}{side}"] = dict(Q="A", F=f, B=str(min(i, 7-i)), H="1", L="A", I="B")
    meta["f2v"].pop("I")
    meta["f7r"] = dict(Q="B", F="a", B="1", H="1", L="A", I="H")
    meta["f8r"] = dict(Q="B", F="z", B="1", H="1", L="A", I="P")
    check(len(list(leaves(meta))) == 6, "exclude mixed quire")
    sample = {"f1r": [], "f1r2": ["a"], "f1v": []}
    check(not all(sides(sample, sample)), "empty verso")
    sample["f1v"] = ["b"]
    check(sides(sample, sample) == (["a"], ["b"]), "pool panels")
    meta["f5v"]["H"] = "2"
    meta["f1r2"] = meta["f1r"].copy()
    units = {i: record for i, record, *_rest, reason in leaves(meta) if not reason}
    check(list(units) == [1, 3, 4, 6], "mixed side or foldout")
    check(strata(units)["A", 2, "1", "A"] == ([], [(1, 3), (4, 6)]), "rank")
    sample = dict(page="f1r", toks=iv.tokens("a.b,<->c.de?.[f:h]")[0])
    check(paragraphs([dict(sample, ltype="P0"), dict(sample, ltype="Lp")])["f1r"]
          == ["a", "b", "c", "f"], "paragraphs")
    check(cosine(Counter("aab"), Counter("abb")) == .8, "cosine")
    fake = {1: ["a"]*20, 2: ["b"]*20, 3: ["a"]*20}
    shifted, n, changed = plant(fake, [(1, 2)], 1)
    check(n == changed == 1 and shifted != fake, "replacement")
    check(test(fake, {0: ([(1, 2)], [(2, 3)])}, 2, 5) == (0, 5, 5, 1, 1), "ties")
    check(verdict([(1, .009)]*2) == "supported" and verdict([(1, .01)]*2) == "undecided"
          and verdict([(0, .51)]*2) == "refuted" and verdict([(-1, .5)]*2) == "undecided",
          "decision")


def run(mode, dl, out):
    fixtures()
    check(mode in ("gate", "score"), "mode")
    if mode == "gate":
        out.mkdir(parents=True, exist_ok=False)
    else:
        with (out / "gate.csv").open() as f:
            gates = list(csv.DictReader(f))
        check([r["edition"] for r in gates] == list(PINS) and
              all(int(r["matched"]) >= 5 and int(r["hits"]) >= 16 for r in gates), "failed gate")
    zl = dl / "ZL3b-n.txt"
    meta, _ = iv.read(zl)
    source = {m[1]: n for n, line in enumerate(zl.read_text().splitlines(), 1)
              if (m := iv.HEAD.match(line))}
    ledger, counts, trials, gates, scores = [], [], [], [], []
    for k, (edition, digest) in enumerate(PINS.items()):
        path = dl / f"{edition}-n.txt"
        check(hashlib.sha256(path.read_bytes()).hexdigest() == digest, edition)
        _, loci = iv.read(path)
        tokens = paragraphs(loci)
        info, words = {}, {}
        for i, record, f, panels, reason in leaves(meta):
            recto, verso = sides(panels, tokens)
            ws = recto + verso
            if not reason and not (recto and verso):
                reason = "missing paragraph text"
            ledger.append((edition, i, *record, f, " ".join(panels),
                           " ".join(str(source[p]) for p in panels), len(ws), len(recto), len(verso), reason))
            if not reason:
                info[i], words[i] = record, ws
        groups = strata(info)
        targets = []
        for key, (pairs, controls) in groups.items():
            targets.extend(pairs)
            counts.append((edition, *key, len(pairs), len(controls), len(pairs) if controls else 0,
                           " ".join(f"{a}-{b}" for a, b in pairs),
                           " ".join(f"{a}-{b}" for a, b in controls)))
        check(len({i for pair in targets for i in pair}) == 2*len(targets), "duplicate partner")
        matched = sum(len(t) for t, c in groups.values() if c)
        base = 1286000 + k*1000
        if mode == "gate":
            hits = 0
            for trial in range(1, 21 if matched else 1):
                corpus, draws, changes = plant(words, targets, base+trial)
                stats = test(corpus, groups, base+100+trial)
                hits += stats[3] < .01
                trials.append((edition, trial, draws, changes, *stats, int(stats[3] < .01)))
            gates.append((edition, matched, hits, 20 if matched else 0, int(hits >= 16)))
        else:
            check(matched >= 5, "insufficient units")
            scores.append((edition, *test(words, groups, base+100)))
    stats = "D upper_draws lower_draws upper_p lower_p"
    if mode == "gate":
        write(out, "leaves.csv", "edition folio Q rank H L B F panels zl_lines tokens recto verso exclusion", ledger)
        write(out, "pairs.csv", "edition Q distance H L conjugate other matched targets controls", counts)
        write(out, "plants.csv", "edition trial draws changes "+stats+" detected", trials)
        write(out, "gate.csv", "edition matched hits trials passed", gates)
        print(gates)
        if any(r[1] < 5 for r in gates):
            print("undecided for lack of units")
        elif not all(r[-1] for r in gates):
            print("control-failed")
    else:
        write(out, "score.csv", "edition "+stats, scores)
        print(verdict([(row[1], row[4]) for row in scores]))


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
