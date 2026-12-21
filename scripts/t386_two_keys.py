"""T386 test 7: are Currier A and B one language under two keys? If each book had its own glyph key, some glyph map (a permutation,
or many-to-one) turns A's word list into B's, and the aligned overlap approaches that of two parts of one language.
Overlap: token-mass overlap of word forms (T052). Herbal A vs herbal B (topic held, T082), N tokens per side from random whole pages,
DRAWS draws. Map search: hill climb over single-glyph reassignments (many-to-one) and swaps, from identity, frequency rank and random
permutations; glyphs with < MING tokens in a sample stay fixed; both directions, best kept. Gap fraction
g = (best mapped overlap - identity overlap - search lift on same-language pairs) / (same-language ceiling - identity overlap).
Controls: Pliny NH 20-23 vs 24-27 with part 2 re-keyed by a random letter permutation; herbal A part 2 re-keyed by a random glyph
permutation (both must recover g >= .8); Latin Bible vs Italian and German Bible (different passages; must stay g <= .4).
Usage: t386_two_keys.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [control]"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t386_common import bible_words, load, pliny_words  # noqa: E402

N, DRAWS, MING, NRAND, SEED = 1600, 3, 20, 2, 386


def overlap_from(src, dstp):
    ns = sum(src.values()); return sum(min(c / ns, dstp.get(w, 0.)) for w, c in src.items())


class Search:
    def __init__(self, src, dst):
        self.types = list(src.items()); self.ns = sum(src.values()); nd = sum(dst.values()); self.dstp = {w: c / nd for w, c in dst.items()}
        gs = collections.Counter(); gd = collections.Counter()
        for w, c in src.items():
            for g in w: gs[g] += c
        for w, c in dst.items():
            for g in w: gd[g] += c
        self.free = [g for g, c in gs.most_common() if c >= MING]; self.targets = [g for g, c in gd.most_common() if c >= MING]
        self.rank = dict(zip(self.free, self.targets + self.free[len(self.targets):]))

    def score(self, m):
        out = collections.Counter()
        for w, c in self.types: out[tuple(m.get(g, g) for g in w)] += c
        return sum(min(c / self.ns, self.dstp.get(w, 0.)) for w, c in out.items())

    def climb(self, m, perm_only):
        """Steepest ascent; each move rescores only the types holding a moved glyph."""
        m = dict(m); img = [tuple(m.get(g, g) for g in w) for w, _ in self.types]; M = collections.Counter()
        for (w, c), s in zip(self.types, img): M[s] += c
        has = collections.defaultdict(list)
        for i, (w, _) in enumerate(self.types):
            for g in set(w): has[g].append(i)
        f = lambda s, v: min(v / self.ns, self.dstp.get(s, 0.))
        best = sum(f(s, v) for s, v in M.items())

        def delta(m2, idx):
            ch = collections.Counter(); new = {}
            for i in idx:
                t = tuple(m2.get(g, g) for g in self.types[i][0])
                if t != img[i]: c = self.types[i][1]; ch[img[i]] -= c; ch[t] += c; new[i] = t
            return sum(f(s, M[s] + d) - f(s, M[s]) for s, d in ch.items() if d), new, ch

        while True:
            top = None
            moves = [] if perm_only else [({g: t}, has[g]) for g in self.free for t in self.targets if m.get(g, g) != t]
            for i, a in enumerate(self.free):
                for b in self.free[i + 1:]: moves.append(({a: m.get(b, b), b: m.get(a, a)}, sorted(set(has[a]) | set(has[b]))))
            for mv, idx in moves:
                m2 = dict(m); m2.update(mv); d, new, ch = delta(m2, idx)
                if top is None or d > top[0]: top = (d, m2, new, ch)
            if top is None or top[0] <= 1e-4: return best, m
            best += top[0]; m = top[1]
            for i, t in top[2].items(): img[i] = t
            for s, d in top[3].items(): M[s] += d

    def run(self, r, perm_only=False):
        starts = [{}, dict(self.rank)]
        for _ in range(NRAND):
            img = self.free[:]; r.shuffle(img); starts.append(dict(zip(self.free, img)))
        return max((self.climb(s, perm_only) for s in starts), key=lambda x: x[0])


def sample(pages, n, r, exclude=()):
    keys = [k for k in pages if k not in exclude]; r.shuffle(keys); out, used = [], []
    for k in keys:
        if len(out) >= n: break
        out += pages[k]; used.append(k)
    return collections.Counter(out[:n]), used


def both(a, b, r):
    s1, m1 = Search(a, b).run(r); s2, m2 = Search(b, a).run(r)
    return (s1, m1, "A->B") if s1 >= s2 else (s2, m2, "B->A")


def rekey(c, r, units):
    img = units[:]; r.shuffle(img); m = dict(zip(units, img)); out = collections.Counter()
    for w, k in c.items(): out[tuple(m.get(g, g) for g in w)] += k
    return out


def ctr(ws): return collections.Counter(tuple(w) for w in ws)


if __name__ == "__main__":
    repo, bib, dl, src, outp = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[4], sys.argv[5], Path(sys.argv[6]); r = random.Random(SEED)
    L, sec = load(repo, src); pages = {"A": collections.defaultdict(list), "B": collections.defaultdict(list)}
    for l, s in zip(L, sec):
        if s == "H" and l[0] in pages: pages[l[0]][l[1]] += [tuple(w) for w in l[2]]
    rows, ctl = [], []
    pl = pliny_words(dl); half = len(pl) // 2; P1, P2 = ctr(pl[:N]), ctr(pl[half:half + N]); ceil = overlap_from(P1, {w: c / N for w, c in P2.items()})
    letters = sorted({g for w in P2 for g in w})
    for s in range(3):
        K = rekey(P2, r, letters); o0 = Search(P1, K).score({}); sb, _ = Search(P1, K).run(r); g = (sb - o0) / (ceil - o0)
        rows.append((f"Pliny 20-23 vs 24-27 re-keyed (seed {s})", o0, sb, ceil, g)); ctl.append(g >= .8)
        print(rows[-1], file=sys.stderr, flush=True)
    a1, used = sample(pages["A"], N, r); a2, _ = sample(pages["A"], N, r, used)
    ga = collections.Counter(g for w, c in a2.items() for g in w for _ in range(c)); units = [g for g, c in ga.items() if c >= MING]
    K = rekey(a2, r, units); ceilA = Search(a1, a2).score({}); o0 = Search(a1, K).score({}); sb, _ = Search(a1, K).run(r); g = (sb - o0) / (ceilA - o0)
    rows.append(("Herbal A half vs half, part 2 re-keyed", o0, sb, ceilA, g)); ctl.append(g >= .8); print(rows[-1], file=sys.stderr, flush=True)
    lat = bible_words(bib, "Latin")
    for lang in ("Italian", "German"):
        t = bible_words(bib, lang); src_c, dst_c = ctr(lat[:N]), ctr(t[30000:30000 + N]); c2 = ctr(t[:N])
        o0 = Search(src_c, dst_c).score({}); sb, _, _ = both(src_c, dst_c, r); ce = Search(c2, dst_c).score({}); g = (sb - o0) / (ce - o0)
        rows.append((f"Latin Bible vs {lang} Bible (negative)", o0, sb, ce, g)); ctl.append(g <= .4); print(rows[-1], file=sys.stderr, flush=True)
    ok = all(ctl); md = [f"## T386 test 7: A and B as one language under two keys ({src})\n",
                         f"Token-mass overlap of word forms, {N} tokens per side. Map search: single-glyph reassignments (many-to-one) and swaps, "
                         f"from identity, frequency rank and {NRAND} random permutations; glyphs with < {MING} tokens fixed.\n",
                         "| Pair | Identity overlap | Best mapped overlap | Ceiling | Gap fraction g |", "|---|---:|---:|---:|---:|"]
    md += [f"| {n} | {a:.3f} | {b:.3f} | {c:.3f} | {g:.2f} |" for n, a, b, c, g in rows]
    verdict = "control-failed" if not ok else "controls only"
    if ok and sys.argv[7:] != ["control"]:
        V = []
        for d in range(DRAWS):
            a, ua = sample(pages["A"], N, r); b, ub = sample(pages["B"], N, r)
            a2, _ = sample(pages["A"], N, r, ua); b2, _ = sample(pages["B"], N, r, ub)
            oid = Search(a, b).score({}); best, m, dirn = both(a, b, r)
            ceilV = (Search(a, a2).score({}) + Search(b, b2).score({})) / 2
            lift = statistics.mean([Search(a, a2).run(r)[0] - Search(a, a2).score({}), Search(b, b2).run(r)[0] - Search(b, b2).score({})])
            pbest, pm = max(Search(a, b).run(r, True), Search(b, a).run(r, True), key=lambda x: x[0])
            g = (best - oid - lift) / (ceilV - oid); V.append(g)
            chg = ", ".join(f"{''.join(k)}->{''.join(v)}" for k, v in sorted(m.items()) if k != v)
            md.append(f"| Herbal A vs herbal B, draw {d + 1} ({dirn}; permutation only {pbest:.3f}; same-language lift {lift:+.3f}) | {oid:.3f} | {best:.3f} | {ceilV:.3f} | {g:.2f} |")
            md.append(f"| map: {chg or 'identity'} | | | | |")
            print(md[-2], file=sys.stderr, flush=True)
        gm = statistics.mean(V)
        verdict = ("supported: a glyph map brings A close to B" if gm >= .6 else "refuted: no glyph map brings A much closer to B" if gm <= .3 else "undecided") + f" (mean g {gm:.2f})"
    md += ["", "- Controls: both re-keyed texts must recover g >= .8; Latin to Italian and German must stay g <= .4: " + ("pass" if ok else "FAIL"),
           "- Rule, fixed before the run: Voynich g (mean over draws, after subtracting the search's lift on same-language pairs) >= .6 "
           "supported, <= .3 refuted, else undecided; both transcriptions.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
