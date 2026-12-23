"""Recount with the conventions found after the blind pass."""
from collections import Counter
from dataclasses import replace
from functools import partial
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1322_count as b


def glyphs(text, stage=2):
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = re.sub(r"<[^>]*>", "", text.replace("<->", "."))
    # A rare gallows may be recorded with no trailing h.
    text = re.sub(r"\{?c@\d{3};h?\}?", "T", text)
    text = re.sub(r"@\d{3};", "X", text)
    text = re.sub(r"[{}'\s]" if stage == 2 else r"[{}\s]", "", text)
    parts = re.findall("c[ktfp]h|ch|sh|[a-zTX?]", text)
    return parts


def revise(raw, stage=4):
    pages = b.parse(raw)
    for lines in pages.values():
        for j, line in enumerate(lines):
            m = b.LOCUS.match(raw[line.source-1])
            loc, text = m[3], m[5]
            parts = glyphs(text, min(stage, 2))
            first = parts[0] if parts else "?"
            gallows = None if first in ("?", "X") else int(first in
                ("t", "k", "p", "f", "cth", "ckh", "cph", "cfh", "T"))
            adjacent = line.adjacent
            if j and stage >= 3:
                step = line.key[1]-lines[j-1].key[1]
                adjacent = loc == "*" or (loc == "+" and step == 1) or (loc == "=" and step != 1)
            draw = "<->" in text if stage >= 4 else line.drawing
            lines[j] = replace(line, length=len(parts), tall=gallows, adjacent=adjacent, drawing=draw)
    return pages


def ref(lines, marks, omit_last):
    # Every same-page successor with a mark disqualifies the preceding P locus.
    lengths = [x.length for x, y in zip(lines, lines[1:]) if y.key not in marks]
    if not omit_last:
        lengths.append(lines[-1].length)
    return lengths


def fit(pairs, order, means):
    stats = list(b.estimate(pairs, order, partial(b.simulate, shuffle=True)))
    by = Counter()
    for (pg, _), (short, tall, marked) in pairs.items():
        if marked:
            by[pg, 0] += 1
            by[pg, 1] += tall
            by[pg, 2] += 1-short
    expected = sum(by[pg, 1]*by[pg, 2]/by[pg, 0] for pg in order if by[pg, 0])
    a, n, c, m = stats[:4]
    means.append((stats[8], stats[14]))
    stats[8] = expected/n-(a+c-expected)/m
    return stats


def counts(pairs):
    return [sum(1 for short, tall, marked in pairs.values()
                if short == s and marked and (tall or not gallows))
            for s in (0, 1) for gallows in (1, 0)]


def audit(dl, out):
    steps, changes, inventories, keys = [], [], [], []
    for edition in b.FILES[:2]:
        raw = (dl/(edition+"-n.txt")).read_text().splitlines()
        original = b.parse(raw)
        marks = {x.key for lines in original.values() for x in lines if x.mark}
        previous, prior_pairs = {}, {}
        for i, stage in enumerate(("blind", "rare", "apostrophe", "locator", "drawing", "median", "cut")):
            pg = original if not i else revise(raw, i)
            kwargs = dict(ref_fn=ref if i >= 5 else b.reference, integer_cut=i >= 6)
            facts, ledger, pairs = b.prepare(pg, marks, **kwargs)
            p70 = b.prepare(pg, marks, cutoff=.7, **kwargs)[2]
            nodraw = b.prepare(pg, marks, no_draw=True, **kwargs)[2]
            current = {x.key: x for lines in pg.values() for x in lines}
            def changed(attr):
                return sum(getattr(current[k], attr) != getattr(v, attr) for k, v in previous.items())
            differences = [k for k in prior_pairs.keys() & pairs.keys() if prior_pairs[k][0] != pairs[k][0]]
            for k in sorted(differences):
                changes.append((edition, stage, *k, current[k].source, prior_pairs[k][0], pairs[k][0]))
            steps.append((edition, stage, changed("length"), changed("tall"), changed("adjacent"),
                          changed("drawing"), facts["mg"], len(differences), *counts(pairs),
                          *counts(p70), *counts(nodraw)))
            previous, prior_pairs = current, pairs
        # Reconcile the quick count, whose scope predates the numeric-page filter.
        for include in (False, True):
            tally, marked = Counter(), set()
            for line in raw:
                m = re.match(r"<(f(?:\d+[rv]\d?|Ros))\.(\d+),[@+*=~&]?P\w?>\s*(.*)", line)
                if not m or (not include and m[1] == "fRos"):
                    continue
                t = glyphs(m[3])
                first = t[0] if t else "?"
                flag = "<%>" in m[3]
                if flag:
                    marked.add((m[1], m[2]))
                tally[flag, "n"] += 1
                tally[flag, "usual"] += first in ("k", "t", "p", "f", "ckh", "cth", "cph", "cfh")
                tally[flag, "rare"] += first == "T"
            keys.append(marked)
            inventories.append((edition, int(include), *(tally[z, t] for z in (True, False)
                                for t in ("n", "usual", "rare"))))
    b.save(out/"steps.csv", "edition stage length_changes opening_changes pair_changes gap_changes "
           "marked_gallows short_switches full_g full_n short_g short_n g70f n70f g70s n70s "
           "clear_gf clear_nf clear_gs clear_ns", steps)
    b.save(out/"changes.csv", "edition stage page line source was_short now_short", changes)
    b.save(out/"quick.csv", "edition rosettes marked usual_m rare_m unmarked usual_u rare_u", inventories)
    b.save(out/"overlap.csv", "rosettes common_marks", [(i, len(keys[i]&keys[i+2])) for i in (0, 1)])


def run(dl, out):
    b.check(glyphs("{c@132;}") == ["T"] and glyphs("c'th") == ["cth"], "rare bench")
    means = []
    b.run(dl, out, partial(fit, means=means), partial(b.prepare, ref_fn=ref, integer_cut=True), revise)
    b.save(out/"sample_means.csv", "simulated tol_mean", means)
    audit(dl, out)


if __name__ == "__main__":
    b.cli(run)
