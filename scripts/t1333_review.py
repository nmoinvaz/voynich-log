"""Recount ring pairs with the conventions identified after the blind commit."""
from collections import defaultdict
from dataclasses import replace
from math import sqrt
from pathlib import Path
from random import Random
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1333_count as b

HEADER = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=[AB]")
ROW = re.compile(r"<(f\d+[rv]\d?)\.(\d+[a-z]?),([@+*=~&]?)([A-Z]\w)>\s*(.*)")


def category(word):
    if re.fullmatch("[a-z]+", word) and re.match("c[ktpf]h", word):
        return word[1]
    return b.classify(word)


def read(raw, first):
    rows = []
    for n, line in enumerate(raw, 1):
        loc = ROW.match(line)
        if not loc:
            continue
        page, num, marker, kind, text = loc.groups()
        parts = b.tokens(text)
        rows.append(b.Unit(page, num, marker, kind, n, text, first(parts[0]) if parts else ""))
    return rows


def group(units, mode):
    if mode != "same_type":
        return b.chains(units, mode)
    data = defaultdict(list)
    for page, runs in b.chains(units, "primary").items():
        for seq in runs:
            last = None
            for x in seq:
                if x.kind != last:
                    data[page].append([])
                data[page][-1].append(x)
                last = x.kind
    return data


def paragraph(u):
    t = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", u.text)
    t = re.sub(r"<[^>]*>|[{}]", "", t.replace("<->", ".|."))
    opening = post = ""
    pending = False
    for word in re.split(r"[.,]", t):
        if word == "|":
            pending = True
            continue
        label = category(word)
        if label:
            if pending and opening and not post:
                post = label
            opening = opening or label
            pending = False
    return opening, post


def references(units, names, tagged):
    labels, margin, stems = defaultdict(list), defaultdict(list), defaultdict(list)
    for x, y in zip(units, units[1:]):
        if (x.page == y.page and x.kind == y.kind and x.kind.startswith("L")
                and x.label and y.label):
            labels[x.page].append((x, y))
    prev = None
    for y in units:
        if not y.kind.startswith("P") or y.page not in tagged:
            continue
        op, post = paragraph(y)
        if not op:
            continue
        if prev:
            x, before, restart = prev
            if x.page == y.page and y.marker != "@" and "<%>" not in y.text and "<$>" not in x.text:
                margin[y.page].append((replace(x, label=before), replace(y, label=op)))
                if restart and post:
                    stems[y.page].append((replace(x, label=restart), replace(y, label=post)))
        prev = (y, op, post)
    return {"openers_ring": {k: v for k, v in margin.items() if k in names},
            "openers": margin, "stem": stems, "labels": labels}


def draws(blocks):
    rng = Random(737)
    for _ in range(b.N):
        hits = 0
        for original, target in blocks:
            labels = original[:]
            rng.shuffle(labels)
            if isinstance(target, tuple):
                for j in target:
                    hits += labels[j-1]+labels[j] in b.TARGET
            else:
                for j, allowed in target:
                    hits += labels[j] in allowed
        yield hits


def exchange(pairs):
    valid = {k: set(t[1] for t in b.TARGET if t[0] == k) for k in b.CLASSES}
    blocks = []
    for page in sorted(pairs):
        rows = pairs[page]
        blocks.append(([y.label for _, y in rows],
                       [(i, valid[x.label]) for i, (x, _) in enumerate(rows) if valid[x.label]]))
    return list(draws(blocks))


def shuffled(groups, strict, singles=False):
    blocks = []
    for seqs in groups.values():
        active = [seq for seq in seqs if singles or len(seq) > 1]
        for runs in ([[s] for s in active] if strict else [active]):
            labels, steps = [], []
            for seq in runs:
                steps.extend(range(len(labels)+1, len(labels)+len(seq)))
                labels.extend(u.label for u in seq)
            if steps:
                blocks.append((labels, tuple(steps)))
    return list(draws(blocks))


def summary(obs, values):
    data = list(b.stats(obs, values))
    data[1] *= sqrt((len(values)-1)/len(values))
    data[3] = data[1]/sqrt(len(values))
    return data


def run(dl, out):
    tagged = set()
    audit = []
    def reader(raw, first):
        tagged.clear()
        tagged.update(h[1] for line in raw if (h := HEADER.match(line)))
        units = read(raw, first)
        multi = group(units, "primary")
        earlier = b.parse(raw)
        labels = {u.source: u.label for u in earlier}
        rings = [u for u in units if u.kind in b.TYPES]
        o = sum(v for v, _ in b.margin(b.edges(multi))[2].values())
        null = summary(o, shuffled(multi, False, True))
        audit.append((len(earlier)-len(units), sum(labels[u.source] != u.label for u in rings),
                      sum(len(s) == 1 for seq in multi.values() for s in seq),
                      null[0], null[2], sum(len(b.tokens(u.text)) <= 2 for u in rings)))
        return units

    b.check(category("ckhy") == "k" and category("cth") == "t", "compound")
    toy = read(["<f1r.1,@Ri> y", "<f1r.2,@Ro> d", "<f1r.3,@Ri> o"], category)
    b.check(not b.edges(group(toy, "same_type")), "type switch")
    b.run(dl, out, category, group, lambda u, p: references(u, p, tagged), exchange, shuffled,
          reader, summary, lambda p: b.bootstrap(dict(sorted(p.items()))))
    b.save(out, "audit.csv", "edition excluded_loci changed_classes singletons "
           "pooled_mean_with_singletons pooled_p_with_singletons short_units",
           [(edition, *row) for edition, row in zip(("ZL3b", "IT2a"), audit)])


if __name__ == "__main__":
    b.cli(run)
