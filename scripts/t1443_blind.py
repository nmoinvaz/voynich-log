"""First pass on paragraph openings and ending pairs."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

GLYPH = re.compile("c[tkpf]h|[cs]h|[a-z]")


def parse(rows):
    page = last = None
    for row in rows:
        head = re.match(r"<(f\d+[rv]\d?)>", row)
        if head:
            page = head[1] if "$L=B" in row else None
        loc = re.match(r"<((f\d+[rv]\d?)\.\d+),([@+*=~&]?)P\w?>\s*(.*)", row)
        if not loc or page != loc[2]:
            continue
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", loc[4])
        body = re.sub(r"<[^>]*>|[{}]", "", text.replace("<->", "."))
        words = [tuple(GLYPH.findall(w)) for w in re.split("[.,]", body)
                 if re.fullmatch("[a-z]+", w)]
        if words:
            start = page != last or loc[3] == "@" or "<%>" in text
            yield loc[1], start, words
            last = page


def write(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        output = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        output.writeheader()
        output.writerows(rows)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def choose(lines):
    freq = Counter(w for _, _, words in lines for w in words)
    targets, refs = [], []
    for locus, start, words in lines:
        if not start:
            continue
        for i, word in enumerate(words, 1):
            if freq[word] != 1 or len(word) < 2 or {"p", "f"}.intersection(word):
                continue
            if i == 2:
                targets.append((locus, i, word))
            elif 3 <= i < len(words):
                refs.append((locus, i, word))
    return targets, refs


def equal_pairs(words):
    counts = Counter(w[-2:] for w in words)
    return sum(math.comb(n, 2) for n in counts.values())


def simulate(words, pool, draws, seed):
    bins = defaultdict(list)
    for w in pool:
        bins[len(w)].append(w)
    bins_used = [min(bins, key=lambda k:(abs(k-len(w)), k)) for w in words]
    rng = random.Random(seed)
    return [equal_pairs([rng.choice(bins[k]) for k in bins_used]) for _ in range(draws)], bins_used


def plant(words, seed):
    chosen = set(random.Random(seed).sample(range(len(words)), round(.30*len(words))))
    return [word[:-3]+tuple("edy") if i in chosen else word for i, word in enumerate(words)], chosen


def result(name, words, sims):
    n = len(words)
    pairs = math.comb(n, 2)
    same = equal_pairs(words)
    hits = sum(s >= same for s in sims)
    return dict(arm=name, n=n, pairs=pairs, same=same, rate=same/pairs, reference=mean(sims)/pairs,
                draws=len(sims), hits=hits, p=(hits+1)/(len(sims)+1))


def run(data, out):
    lines = list(parse((data/"ZL3b-n.txt").read_text().splitlines()))
    targets, refs = choose(lines)
    words = [w for _, _, w in targets]
    sims, bins = simulate(words, [w for _, _, w in refs], 1000, 1443)
    planted, chosen = plant(words, 1443)
    rows = [result("planted", planted, sims), result("real", words, sims)]
    write(out/"summary.csv", rows)
    write(out/"targets.csv", [dict(locus=loc, slot=k, length=len(w), matched=bins[i],
                                    planted=int(i in chosen)) for i,(loc,k,w) in enumerate(targets)])
    write(out/"pool.csv", [dict(lines=len(lines), paragraphs=sum(s for _,s,_ in lines),
                                targets=len(words), reference=len(refs), planted=len(chosen),
                                unmatched=sum(len(w)!=b for w,b in zip(words,bins)))])


def test(mutate):
    raw = ["<f1r> $L=A", "<f1r.1,@P0> a.b", "<f2v> $L=B", "<f2v.1,+P0> a.bch.ef.abc.zz",
           "<f2v.2,+P0> a.b.abc", "<f2v.3,*P0> <%>a,{ckh}y<->shi.d",
           "<f2v.4,@P0> a.d[sh:t]"]
    lines = list(parse(raw))
    require(len(lines)==4 and sum(s for _,s,_ in lines)==3, "paragraphs")
    targets, refs = choose(lines)
    require([w for _,_,w in targets] == [("b","ch"), ("ckh","y"), ("d","sh")], "targets")
    require([w for _,_,w in refs] == [("sh","i")], "reference")
    words = [tuple(w) for w in ("abc", "dbc", "ebc", "xyz")]
    require(equal_pairs(words) == 3+int(mutate), "unordered pairs")
    sims, bins = simulate(words, [tuple("wa"), tuple("keep")], 6, 0)
    require(bins == [2]*4 and sims == [6]*6, "matched sampling")
    require(result("real", words, [2,3,4])["p"] == .75, "ties and plus one")
    synthetic, chosen = plant(words, 1)
    require(len(chosen)==1 and tuple("edy") in synthetic, "plant")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(*map(Path, sys.argv[1:]))
