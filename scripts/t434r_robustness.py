"""T434r (exploratory, designed after T434a-c were scored): robustness checks, no decision rules.

1. T434a in glyph units: widths counted in glyphs (cth ckh cph cfh ch sh as one) instead of EVA characters, Voynich and the
   five greedy pours.
2. T434b inside the Voynich: paragraph-final lines stop where the text stops, not at the margin, so if F measures fitting
   to the margin it should vanish there (width proxy: the previous full line of the paragraph). Also full lines with
   their m-final last words removed (is the fit only the line-final m?).
3. T434c given the rest of the word: the first-glyph score compared against MID and LS tokens with the same rest (the word
   minus its first glyph), so a different vocabulary after stems can't make R.
4. T434a with the first glyph stripped from the next line's first and second words, in case line-start glyphs were added
   after the line was laid out (they would blur the carried word's length).
6. Tall glyphs (k, t, p, f and the bench gallows) in the first two glyphs, and the second glyph of o-initial words, for
   LS, PG and MID tokens (pooled), to ask whether post-stem words keep tall strokes away from the drawing.
5. T434c's first-glyph shares, page-matched: LS, PG and MID shares on the pages with stem gaps, each page weighted by its
   PG count (T434c's printed table pools all pages, so section mix enters it). Labels pooled, for reference.

Usage: t434r_robustness.py REPO BIBLES WORK DL OUT_DIR
"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402
import t434b_last_word_fill as B  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402

GL = re.compile(r"cth|ckh|cph|cfh|ch|sh")
MAP = {"cth": "T", "ckh": "K", "cph": "P", "cfh": "F", "ch": "C", "sh": "S"}


def glyphs(w): return GL.sub(lambda m: MAP[m[0]], w)


if __name__ == "__main__":
    repo, bibles, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[5])
    md = ["## T434r (exploratory): robustness of T434a-c\n"]
    streams = {"Latin": T.bible_words(bibles, "Latin"), "Italian": T.bible_words(bibles, "Italian"), "German": T.bible_words(bibles, "German"),
               "Naibbe": [glyphs(w) for w in T.naibbe_words(repo)], "Timm": [glyphs(w) for w in T.timm_words(repo)]}
    md += ["### 1. T434a with widths in glyphs\n", "| Transcription | Voynich G (95% CI) | Greedy pours: G (lowest CI lower bound) |", "|---|---|---|"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v)
        for l in L: l["words"] = [glyphs(w) for w in l["words"]]
        idx = A.eligible(L); pages = [l["page"] for l in L]; rnd = random.Random(A.SEED)
        sv = A.gstat(A.rows_from([l["words"] for l in L], pages, idx), rnd)
        gs = [A.gstat(A.rows_from(A.pour(L, st, random.Random(A.SEED + len(n)), "greedy"), pages, idx), rnd) for n, st in streams.items()]
        md.append(f"| {v} | {A.fmt(sv)} | {', '.join('%+.3f' % s['G'] for s in gs)} ({min(s['lo'] for s in gs):+.3f}) |")
    md += ["", "### 2. T434b on paragraph-final lines, and without m-final last words\n", "| Transcription | Line set | Lines | F (95% CI) |", "|---|---|---:|---|"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); pages = [l["page"] for l in L]; words = [l["words"] for l in L]; rnd = random.Random(B.SEED)
        tg = B.targets(L)
        fin = [(i, [i - 1]) for i, l in enumerate(L) if l["pend"] and not l["pstart"] and l["clean"] and not l["gap"] and l["ltype"] == "P0"
               and len(l["words"]) >= 3 and i > 0 and L[i - 1]["page"] == l["page"] and B.full_line(L[i - 1])]
        nom = [(i, nb) for i, nb in tg if not words[i][-1].endswith("m")]
        for name, t in (("full lines (T434b)", tg), ("full lines, last word not ending in m", nom), ("paragraph-final lines", fin)):
            s = B.fstat(B.rows(words, pages, t), rnd); md.append(f"| {v} | {name} | {s['n']} | {B.fmt(s)} |")
    md += ["", "### 3. T434c given the rest of the word\n",
           "Each PG and LS token's score minus the mean score of MID tokens with the same rest (word minus first glyph); tokens whose rest "
           "has no MID token are dropped. R = PG shift / LS shift. 95% CI from 1,000 page bootstraps.\n",
           "| Transcription | PG tokens kept | LS tokens kept | PG shift | LS shift | R (95% CI) |", "|---|---:|---:|---:|---:|---|"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); toks = C.tokens(L); fold = C.folds(toks); s = C.scores(toks, fold); rnd = random.Random(C.SEED)
        rest = lambda w: w[len(C.first(w)):]
        mid = collections.defaultdict(list)
        for t, x in zip(toks, s):
            if t[2] == "MID": mid[rest(t[3])].append(x)
        mm = {r: sum(v_) / len(v_) for r, v_ in mid.items()}
        gpages = {t[0] for t in toks if t[2] == "PG"}
        rows = [(t[0], t[2], x - mm[rest(t[3])]) for t, x in zip(toks, s) if t[2] in ("PG", "LS") and rest(t[3]) in mm and t[0] in gpages]
        by = collections.defaultdict(lambda: collections.defaultdict(list))
        for p, k, d in rows: by[p][k].append(d)
        pages = sorted(p for p in by if by[p]["PG"])

        def ratio(ps):
            a = [d for p in ps for d in by[p]["PG"]]; b = [d for p in ps for d in by[p]["LS"]]
            return sum(a) / len(a), sum(b) / len(b)
        a, b = ratio(pages); bs = []
        for _ in range(1000):
            x, y = ratio([pages[rnd.randrange(len(pages))] for _ in pages]); bs.append(x / y)
        bs.sort()
        md.append(f"| {v} | {sum(len(by[p]['PG']) for p in pages)} | {sum(len(by[p]['LS']) for p in pages)} | {a:+.3f} | {b:+.3f} | "
                  f"{a / b:+.3f} ({bs[25]:+.3f} to {bs[974]:+.3f}) |")
    md += ["", "### 4. T434a with the first glyph stripped from the next line's first and second words\n", "| Transcription | Pairs | G (95% CI) | beta x1 | beta x2 |", "|---|---:|---|---:|---:|"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); idx = A.eligible(L); pages = [l["page"] for l in L]; words = [l["words"] for l in L]; rows = []
        for i in idx:
            a, b = words[i], words[i + 1]
            rows.append((pages[i], T.width(a), len(b[0]) - len(C.first(b[0])) + 1, len(b[1]) - len(C.first(b[1])) + 1, T.width(b), len(a[-1]) + 1))
        s = A.gstat(rows, random.Random(A.SEED)); md.append(f"| {v} | {s['n']} | {A.fmt(s)} | {s['b1']:+.3f} | {s['b2']:+.3f} |")
    gl = ["o", "ch", "q", "sh", "d", "y", "s", "t", "k", "a", "l", "cth", "p"]
    md += ["", "### 5. First-glyph shares on pages with stem gaps, weighted by each page's post-stem count\n"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); toks = C.tokens(L); by = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
        for t in toks: by[t[0]][t[2]][C.first(t[3])] += 1
        gp = [p for p in by if by[p]["PG"] and by[p]["MID"] and by[p]["LS"]]
        md += [f"{v}, {len(gp)} pages:\n", "| Position | " + " | ".join(gl) + " |", "|---|" + "---:|" * len(gl)]
        for k in ("LS", "PG", "MID"):
            acc = collections.Counter(); W = 0
            for p in gp:
                w = sum(by[p]["PG"].values()); n = sum(by[p][k].values()); W += w
                for g, c in by[p][k].items(): acc[g] += w * c / n
            md.append(f"| {k} | " + " | ".join(f"{acc[g] / W:.3f}" for g in gl) + " |")
        lab = collections.Counter(C.first(w) for x in T.vlabels(repo, v) for w in x["words"]); n = sum(lab.values())
        md += [f"| labels (all pages) | " + " | ".join(f"{lab[g] / n:.3f}" for g in gl) + " |", ""]
    md += ["### 6. Tall glyphs near the start, and what follows a first o\n", "| Transcription | Position | Tall glyph in first two | o-words: k second | t second | l second |", "|---|---|---:|---:|---:|---:|"]
    TALL = ("k", "t", "p", "f", "cth", "ckh", "cph", "cfh")
    for v in ("ZL", "IT2a"):
        toks = C.tokens(T.vlines(repo, v)); n = collections.Counter(); tall = collections.Counter(); g2 = collections.defaultdict(collections.Counter)
        for _, _, k, w in toks:
            g = C.G1.findall(w); n[k] += 1; tall[k] += any(x in TALL for x in g[:2])
            if g[0] == "o" and len(g) > 1: g2[k][g[1]] += 1
        for k in ("LS", "PG", "MID"):
            m = sum(g2[k].values()); md.append(f"| {v} | {k} | {tall[k] / n[k]:.3f} | {g2[k]['k'] / m:.2f} | {g2[k]['t'] / m:.2f} | {g2[k]['l'] / m:.2f} |")
    (outd / "t434r.md").write_text("\n".join(md)); print("\n".join(md))
