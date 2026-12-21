"""T386 test 4: a 7-member word set cycling through the bath, star and astro text (baths and doses timed by planet days: Sun, Moon,
Mars, Mercury, Jupiter, Venus, Saturn, then Sun again). If such a set exists, each member is followed by its successor within a few
lines far more often than the reverse.
Text: paragraph lines of sections B, S, A, C, Z in transcription order. Units: whole words, or cores (first and last glyph removed).
Candidates: units with MINC..MAXC tokens. n(a, b): line pairs (i, j), same page, 1 <= j - i <= GAP, with a in line i and b in line j.
s(a, b) = (n(a, b) - n(b, a)) / sqrt(n(a, b) + n(b, a) + 1). Graph: edges with s >= SMIN, top OUT per node. Cycle score S: largest
sum of s over a directed simple 7-cycle (beam search, BEAM paths per start). Null: lines permuted within page among lines of the same
kind (paragraph first, last, other), which keeps line-position vocabulary and order inside lines and breaks order across lines.
Controls: 7 new units planted into the Voynich lines in cyclic order, one every 8-36 words, NCYC cycles in one stretch (fixed spelling
for whole words; random first and last letters for cores); Latin Bible poured into the same lines (negative).
Usage: t386_planet_cycle.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [control]"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t386_common import bible_words, load, pour  # noqa: E402

MINC, MAXC, GAP, SMIN, OUT, BEAM, NNULL, SEED = 6, 150, 4, 1.0, 12, 40, 100, 386
SECS = set("BSACZ")


def unit(w, mode):
    w = tuple(w)
    return w if mode == "whole" else (w[1:-1] if len(w) >= 3 else None)


def prep(L, mode):
    """Lines as (page, kind, unit set) and the candidate set."""
    c = collections.Counter(u for l in L for u in (unit(w, mode) for w in l[2]) if u is not None)
    cand = {u for u, n in c.items() if MINC <= n <= MAXC}
    rows = [(l[1], (l[4], l[5]), frozenset(u for u in (unit(w, mode) for w in l[2]) if u in cand)) for l in L]
    return rows, cand


def counts(rows):
    n = collections.Counter()
    for i, (pg, _, a) in enumerate(rows):
        if not a: continue
        for j in range(i + 1, min(len(rows), i + GAP + 1)):
            if rows[j][0] != pg: break
            for x in a:
                for y in rows[j][2]:
                    if x != y: n[(x, y)] += 1
    return n


def best_cycle(n):
    s = {}
    for (a, b), v in n.items():
        if (a, b) in s: continue
        w = n.get((b, a), 0); d = math.sqrt(v + w + 1); s[(a, b)] = (v - w) / d; s[(b, a)] = (w - v) / d
    out = collections.defaultdict(list)
    for (a, b), v in s.items():
        if v >= SMIN: out[a].append((v, b))
    for a in out: out[a] = sorted(out[a], reverse=True)[:OUT]
    best = (0., ())
    for a in out:
        paths = [(0., (a,))]
        for _ in range(6):
            nxt = [(sc + v, p + (b,)) for sc, p in paths for v, b in out.get(p[-1], ()) if b not in p]
            paths = sorted(nxt, reverse=True)[:BEAM]
            if not paths: break
        for sc, p in paths:
            if len(p) == 7 and s.get((p[-1], a), 0) >= SMIN and sc + s[(p[-1], a)] > best[0]: best = (sc + s[(p[-1], a)], p)
    return best


def permuted(rows, r):
    out = list(rows); grp = collections.defaultdict(list)
    for i, (pg, kind, _) in enumerate(rows): grp[(pg, kind)].append(i)
    for idx in grp.values():
        perm = idx[:]; r.shuffle(perm)
        for i, j in zip(idx, perm): out[i] = (rows[i][0], rows[i][1], rows[j][2])
    return out


def null(rows, r, k=NNULL): return [best_cycle(counts(permuted(rows, r)))[0] for _ in range(k)]


def plant(L, ncyc, mode, r):
    """Replace words by 7 new units in cyclic order, one every 8-36 words, starting at a random place."""
    pos = [(i, k) for i, l in enumerate(L) for k in range(len(l[2]))]; total = ncyc * 7
    span = 22 * total; start = r.randrange(max(1, len(pos) - span)); at = start; day = r.randrange(7); new = [list(l[2]) for l in L]
    for _ in range(total):
        if at >= len(pos): break
        i, k = pos[at]; core = ("P", "L", "N", str(day))
        new[i][k] = core if mode == "whole" else (r.choice("bdg"),) + core + (r.choice("lmn"),)
        day = (day + 1) % 7; at += r.randint(8, 36)
    return [(l[0], l[1], [tuple(w) for w in ws], l[3], l[4], l[5]) for l, ws in zip(L, new)]


def z(x, nul): return (x - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9)


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[5], Path(sys.argv[6]); r = random.Random(SEED)
    L, sec = load(repo, src); L = [l for l, s in zip(L, sec) if s in SECS]
    md = [f"## T386 test 4: a 7-member cycle in the bath, star and astro text ({src})\n",
          f"Lines of sections B, S, A, C, Z: {len(L)}, words {sum(len(l[2]) for l in L)}. Pairs: a in a line, b in one of the next {GAP} "
          f"lines of the page; units with {MINC}-{MAXC} tokens; edges s >= {SMIN}; null: lines permuted within page and line kind.\n",
          "| Text | Mode | Cycle score S | Null mean (sd) | z | Planted members found | Cycle |", "|---|---|---:|---:|---:|---:|---|"]
    ok = True; bl = pour(L, bible_words(bib, "Latin")); nulls = {}
    for mode in ("whole", "core"):
        rows, _ = prep(L, mode); nulls[mode] = nv = null(rows, r)
        print(mode, "Voynich null", round(statistics.mean(nv), 2), round(statistics.pstdev(nv), 2), file=sys.stderr, flush=True)
        for ncyc, seeds in ((16, 5), (8, 3)):
            hits = 0
            for s in range(seeds):
                pr, _ = prep(plant(L, ncyc, mode, random.Random(SEED + 100 * ncyc + s)), mode); S, cyc = best_cycle(counts(pr))
                found = sum(1 for u in cyc if u[:3] == ("P", "L", "N")); zz = z(S, nv); hits += zz >= 3 and found >= 5
                md.append(f"| Voynich + {ncyc} planted cycles, seed {s} | {mode} | {S:.1f} | {statistics.mean(nv):.1f} ({statistics.pstdev(nv):.1f}) | {zz:.1f} | {found} | |")
                print(md[-1], file=sys.stderr, flush=True)
            if ncyc == 16 and hits < 4: ok = False
        br, _ = prep(bl, mode); S, cyc = best_cycle(counts(br)); nb = null(br, r, 40); zz = z(S, nb); ok = ok and zz < 3
        md.append(f"| Latin Bible in the same lines | {mode} | {S:.1f} | {statistics.mean(nb):.1f} ({statistics.pstdev(nb):.1f}) | {zz:.1f} | | {' '.join(''.join(u) for u in cyc)} |")
        print(md[-1], file=sys.stderr, flush=True)
    verdict = "control-failed" if not ok else "controls only"
    if ok and sys.argv[7:] != ["control"]:
        zs = {}
        for mode in ("whole", "core"):
            rows, _ = prep(L, mode); S, cyc = best_cycle(counts(rows)); zs[mode] = z(S, nulls[mode])
            show = " ".join(("." if mode == "whole" else "-").join(u) for u in cyc)
            md.append(f"| Voynich | {mode} | {S:.1f} | {statistics.mean(nulls[mode]):.1f} ({statistics.pstdev(nulls[mode]):.1f}) | {zs[mode]:.1f} | | {show} |")
        verdict = "supported: a cycling 7-member set" if max(zs.values()) >= 3 else "refuted: no 7-member cycle beyond line-order chance" if max(zs.values()) < 2 else "undecided"
    md += ["", "- Controls: 16 planted cycles found (z >= 3 and >= 5 of 7 members in the best cycle) in >= 4 of 5 seeds per mode; Latin Bible z < 3: "
           + ("pass" if ok else "FAIL"), "- 8 planted cycles: power only, no rule.",
           "- Rule, fixed before the run: supported if the Voynich reaches z >= 3 in either mode; refuted if z < 2 in both; else undecided. "
           "Both transcriptions.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
