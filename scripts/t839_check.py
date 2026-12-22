"""T839. Does T829's code do what its rule says? Plan: results/t839/plan.md.

Usage: t839_check.py IVTFF_DIR OUTDIR
Reads scripts/t829_junction.py and scripts/t806_tie.py without editing them. Writes OUTDIR/checks.csv and checks.json.
"""
import csv
import json
import math
import sys
from itertools import accumulate
from bisect import bisect_right
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t
import t829_junction as j

ROWS = []
DRAWS = 20


def add(check, reading, passed, detail):
    ROWS.append({"check": check, "reading": reading, "result": "pass" if passed else "FAIL", "detail": detail})
    print(check, reading, "pass" if passed else "FAIL", detail, flush=True)


def rng_for(*parts):
    return np.random.default_rng(Random(" ".join(map(str, (839, *parts)))).getrandbits(64))


def eligible_again(pages):
    """Eligible slots from the pages alone: places 3 to second-last, no drawing gap next to them, no unreadable unit."""
    out = []
    for p, rows in enumerate(pages):
        for n, (words, _) in enumerate(rows):
            for k, (w, g) in enumerate(words):
                gap = False
                for q in (k - 1, k + 1):
                    if 0 <= q < len(words) and words[q][1] != g:
                        gap = True
                if k >= 2 and k < len(words) - 1 and not gap and "?" not in "".join(w):
                    out.append((p, n, k))
    return out


def pairs_again(pages, slots):
    """Touching pairs at distance 1 to 3 from the slot list, as sets of (slot, slot)."""
    where = set(slots)
    seg = {(p, n, k): g for p, rows in enumerate(pages) for n, (words, _) in enumerate(rows) for k, (_, g) in enumerate(words)}
    return [{((p, n, k), (p, n, k + d)) for (p, n, k) in slots if (p, n, k + d) in where and seg[p, n, k + d] == seg[p, n, k]}
            for d in (1, 2, 3)]


def statistic(layout, x_rows, pairs):
    """E1-E3 and D from the definition, one loop per word: page mean, position mean, centered by the null mean."""
    page, pos = layout.page.tolist(), layout.pos.tolist()
    n = len(page)
    by_page, by_pos = {}, {}
    for i in range(n):
        by_page.setdefault(page[i], []).append(i)
        by_pos.setdefault(pos[i], []).append(i)
    totals = [[] for _ in range(3)]
    v = None
    for r_i, x in enumerate(x_rows):
        r = [0.] * n
        for _, own in by_page.items():
            mean = math.fsum(x[i] for i in own) / len(own)
            for i in own:
                r[i] = x[i] - mean
        shift = {k: math.fsum(r[i] for i in own) / len(own) for k, own in by_pos.items()}
        r = [r[i] - shift[pos[i]] for i in range(n)]
        if r_i == 0:
            v = math.fsum(a * a for a in r) / n
        for k, pk in enumerate(pairs):
            totals[k].append(math.fsum(r[a] * r[b] for a, b in pk) / len(pk))
    e = [(tot[0] - math.fsum(tot[1:]) / (len(tot) - 1)) / v for tot in totals]
    return {"E1": e[0], "E2": e[1], "E3": e[2], "D": e[0] - (e[1] + e[2]) / 2}


def rebuilt(pages, layout, draw):
    """The pages after one exchange, built the way a scribe would write them: slot i gets the word of draw[i]."""
    moved = {slot: layout.tokens[s] for slot, s in zip(layout.slots, draw)}
    return [[([(moved.get((p, n, k), w), g) for k, (w, g) in enumerate(words)], starts) for n, (words, starts) in enumerate(rows)]
            for p, rows in enumerate(pages)]


def junctions(pages):
    return [(p, n, k, words[k - 1][0][-1], words[k][0][0]) for p, rows in enumerate(pages)
            for n, (words, _) in enumerate(rows) for k in range(1, len(words))]


def keeps(pages, layout, starts, draws, tail):
    """Violations by kind over these draws, by brute force over slots and then over the rebuilt text."""
    bad = {"not a permutation": 0, "page": 0, "first glyph": 0, "paragraph first": 0, "last glyph": 0, "tail": 0,
           "length": 0, "junction": 0, "ineligible word moved": 0}
    old = junctions(pages)
    for draw in draws:
        if sorted(draw.tolist()) != list(range(len(draw))):
            bad["not a permutation"] += 1
        for i, s in enumerate(draw.tolist()):
            if layout.page[s] != layout.page[i]:
                bad["page"] += 1
            if layout.tokens[s][0] != layout.tokens[i][0]:
                bad["first glyph"] += 1
            if starts[s] != starts[i]:
                bad["paragraph first"] += 1
            if layout.tokens[s][-1] != layout.tokens[i][-1]:
                bad["last glyph"] += 1
            if tail and tuple(layout.tokens[s][-tail:]) != tuple(layout.tokens[i][-tail:]):
                bad["tail"] += 1
            if layout.length[s] != len(layout.tokens[s]):
                bad["length"] += 1
        new = rebuilt(pages, layout, draw)
        bad["junction"] += sum(a != b for a, b in zip(old, junctions(new)))
        kept = {slot for slot in layout.slots}
        for p, rows in enumerate(pages):
            for n, (words, _) in enumerate(rows):
                for k, (w, _) in enumerate(words):
                    if (p, n, k) not in kept and new[p][n][0][k][0] != w:
                        bad["ineligible word moved"] += 1
    return bad


def moved_share(layout, draws):
    return float(np.mean([np.mean(d != np.arange(len(d))) for d in draws]))


def part_a(ivtff):
    for language in "BA":
        for name in t.FILES:
            reading = f"{name} {language}"
            pages, layout, _ = t.load(ivtff, name, language)
            starts = j.starts_of(pages, layout)
            add("a0 eligible slots rederived", reading, eligible_again(pages) == layout.slots,
                f"{len(layout.slots)} slots")
            again = pairs_again(pages, layout.slots)
            same = all({(layout.slots[a], layout.slots[b]) for a, b in zip(*layout.pairs[d])} == again[d] for d in range(3))
            add("b0 pairs rederived", reading, same, "E1, E2, E3 pair sets from the pages")
            for tail in (1, 2):
                cut = j.recell(layout, starts, layout.tokens, layout.length, tail)
                draws = cut.shuffles(rng_for("held", name, language, tail), DRAWS)
                bad = keeps(pages, layout, starts, draws, tail)
                add(f"a{tail} held draws keep page, first, paragraph-first, last" + (" and last two" if tail == 2 else ""),
                    reading, not any(bad.values()), f"{DRAWS} draws, {moved_share(layout, draws):.3f} of slots moved, violations {bad}")
            free = layout.shuffles(rng_for("free", name, language), DRAWS)
            bad = keeps(pages, layout, starts, free, 1)
            add("a-control checker sees a leak (T806 free draws)", reading, bad["last glyph"] > 0 and bad["junction"] > 0,
                f"{bad['last glyph']} last-glyph and {bad['junction']} junction changes found")
            if language == "B":
                part_b(name, language, pages, layout, starts, again)


def part_b(name, language, pages, layout, starts, again):
    reading = f"{name} {language}"
    pairs = [[(a, b) for a, b in zip(*pk)] for pk in layout.pairs]
    for label, tail in (("free", 0), ("held", 1)):
        cut = j.recell(layout, starts, layout.tokens, layout.length, tail)
        draws = cut.shuffles(rng_for("stat", name, language, label), DRAWS)
        got = t.test(cut, cut.length, draws)
        rows = [cut.length.tolist()] + [cut.length[d].tolist() for d in draws]
        mine = statistic(layout, rows, pairs)
        gap = max(abs(got[k] - mine[k]) for k in ("E1", "E2", "E3", "D"))
        add(f"b2 {label} statistic by a second loop", reading, gap < 1e-9,
            f"max diff {gap:.2e}; E1 {mine['E1']:+.4f} E2 {mine['E2']:+.4f} E3 {mine['E3']:+.4f} D {mine['D']:+.4f}")
        if label == "free":
            direct = t.brute(layout, draws[:4])
            subset = t.test(layout, layout.length, draws[:4])
            gap = max(abs(direct[k] - subset[k]) for k in ("E1", "E2", "E3", "D"))
            add("b1 t806 brute equals t806 test", reading, gap < 1e-9, f"4 draws, max diff {gap:.2e}")
        else:
            held_via = j.held_test(layout, starts, layout.tokens, layout.length, rng_for("stat", name, language, label), draws=DRAWS)
            by_hand = t.test(cut, cut.length, cut.shuffles(rng_for("stat", name, language, label), DRAWS))
            add("b4 held_test is t.test on the recelled layout", reading, held_via == by_hand,
                f"D {held_via['D']:+.5f} against {by_hand['D']:+.5f}")


def glyph_table(words, residual, end):
    table = {}
    for w, r in zip(words, residual):
        table.setdefault(w[end], []).append(r)
    mean = {g: math.fsum(v) / len(v) for g, v in table.items()}
    per_word = np.array([mean[w[end]] for w in words])
    return {g: (m - per_word.mean()) / per_word.std() for g, m in mean.items()}


def chain_again(layout, a, b, beta, rng):
    """The plant from its spec: a word per slot from the page, odds exp(beta a[last glyph before] b[first glyph of candidate])."""
    out, previous, at = [], None, -2
    pools = {}
    for i, p in enumerate(layout.page.tolist()):
        pools.setdefault(p, []).append(i)
    for slot, (p, index) in enumerate(zip(layout.page.tolist(), layout.index.tolist())):
        pool = pools[p]
        if index != at + 1:
            previous = pool[rng.integers(len(pool))]
        left = a[layout.tokens[previous][-1]]
        weights = np.exp(np.array([beta * left * b[layout.tokens[c][0]] for c in pool]))
        cumulative = list(accumulate(weights.tolist()))
        pick = min(bisect_right(cumulative, rng.random() * cumulative[-1]), len(pool) - 1)
        previous = pool[pick]
        out.append(previous)
        at = index
    return np.array(out)


def part_c(ivtff):
    gate = json.loads((Path(__file__).resolve().parent.parent / "results/t829/gate.json").read_text())
    for name in t.FILES:
        reading = f"{name} B"
        text = j.Text(ivtff, name, "B").plants(name)
        layout = text.layout
        residual = t.residuals(layout, layout.length[None], text.arm.mean)[0]
        a, b = glyph_table(layout.tokens, residual, -1), glyph_table(layout.tokens, residual, 0)
        const_last = all(len({round(float(text.last[i]), 12) for i in range(len(layout.tokens)) if layout.tokens[i][-1] == g}) == 1
                         for g in a)
        const_first = all(len({round(float(text.first[i]), 12) for i in range(len(layout.tokens)) if layout.tokens[i][0] == g}) == 1
                          for g in b)
        add("c0 odds tables are constant within a glyph", reading, const_last and const_first,
            f"{len(a)} last glyphs, {len(b)} first glyphs")
        close = (max(abs(a[w[-1]] - text.last[i]) for i, w in enumerate(layout.tokens)) < 1e-9
                 and max(abs(b[w[0]] - text.first[i]) for i, w in enumerate(layout.tokens)) < 1e-9)
        add("c0 odds tables match a second computation", reading, close, "last and first glyph residual means")
        beta = gate[name]["arms"]["junction"]["weight"]
        same = 0
        for k in range(3):
            mine = chain_again(layout, a, b, beta, np.random.default_rng(k))
            theirs = j.chain(layout, text.last, text.first, beta, np.random.default_rng(k))
            same += int(np.array_equal(mine, theirs))
        add("c1 plant equals a glyph-keyed re-implementation", reading, same == 3, f"{same} of 3 seeds identical at tilt {beta:.4f}")
        words, length = text.plant("junction", beta, rng_for("plant", name))
        own = [layout.tokens[0]]
        first_old = np.bincount([ord(w[0][0]) % 97 for w in layout.tokens], minlength=97) / len(layout.tokens)
        first_new = np.bincount([ord(w[0][0]) % 97 for w in words], minlength=97) / len(words)
        last_old = np.bincount([ord(w[-1][0]) % 97 for w in layout.tokens], minlength=97) / len(layout.tokens)
        last_new = np.bincount([ord(w[-1][0]) % 97 for w in words], minlength=97) / len(words)
        pages = layout.page
        mean_gap = np.mean([abs(length[pages == p].mean() - layout.length[pages == p].mean()) for p in np.unique(pages)])
        types = lambda ws: {w for w in ws}
        kept_types = sum(1 for w in words if w in types(layout.tokens)) / len(words)
        add("c3 descriptive: what else the plant moves", reading, True,
            f"first-glyph TVD {0.5 * abs(first_old - first_new).sum():.3f}; last-glyph TVD {0.5 * abs(last_old - last_new).sum():.3f}; "
            f"length mean {layout.length.mean():.3f} -> {length.mean():.3f}; mean page-mean shift {mean_gap:.3f}; "
            f"planted slots with the real word kept {np.mean([w == o for w, o in zip(words, layout.tokens)]):.3f}")


def main():
    t.check(len(sys.argv) == 3, __doc__)
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    part_a(ivtff)
    part_c(ivtff)
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["check", "reading", "result", "detail"])
        w.writeheader()
        w.writerows(ROWS)
    print("all pass" if all(r["result"] == "pass" for r in ROWS) else "SOME FAIL")


if __name__ == "__main__":
    main()
