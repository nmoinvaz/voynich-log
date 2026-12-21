"""T412a: is line-initial y the line-start form of another word-initial glyph (o or qo), as Latin hands write a different letter
shape at a fixed place? y-first words open a line 4-6x as often as their mid-line share (36-38% of y-first words open a line).
Scribe's process tested: at the start of a line the scribe writes y where mid-line he would write o (or qo), so the rest of a
line-initial y-word is the rest of an ordinary o- (or qo-) word. Alternative: line-initial y-words are ordinary y-words that the
scribe puts at line starts more often (the rest matches mid-line y-words), or a mix with no single source.
Falsified if the rests of line-initial y-words are predicted best by mid-line y-words (the identity), or by no single other glyph.
Units: paragraph lines that are not a paragraph's first line (display register) with 3+ words. Line-initial word = word 1; mid-line
words = words 2..n-1 (line-final forms left out). Words of 2+ glyphs. Prefix = first glyph, or qo. Rest = the word after the prefix.
Candidates = prefixes with >= 250 mid-line tokens in the layout. Score of a candidate = mean log-likelihood of the line-initial
target words' rests under that candidate's mid-line rest distribution (add-0.5 over all rest types of the layout); each candidate
subsampled to the same size (the smallest candidate count) in each of 400 reps; target words resampled by page (bootstrap).
Win share = share of reps where a candidate scores best. Gap = identity score minus best other score (per rep).
Positive control: Latin and German Bible words poured into the Voynich's own lines (t356.pour); at line starts a source letter's
words (Latin d, German d) are rewritten with a target letter (Latin s, German m; clean() turns w into uu) at a rate that triples the target's line-initial
count. Must pass: the source letter wins >= 95% of reps for the target, in both languages and both layouts' line sets.
Negative control: the same pours with no rewrite. Must pass: no letter with >= 100 line-initial tokens has a non-identity winner in
>= 95% of reps (no false alarm), in both languages and layouts.
Rule, fixed before running. If either control fails: control-failed, the Voynich is not scored. Otherwise, per layout and
transcription: y is "a stand-in for P" if one non-identity candidate P wins >= 95% of reps; "itself" if the identity wins >= 95%;
else "mixed". Verdict per layout: the same answer in ZL and IT2a, else undecided. Other line-start risers (d, s, t) are
exploratory.
Usage: t412a_line_start_y.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
REPS, MINC, ALPHA, SEED, WIN = 400, 250, .5, 412, .95
PLANT = {"Latin": ("d", "s"), "German": ("d", "m")}


def prefix(w):
    return ("q", "o") if tuple(w[:2]) == ("q", "o") else tuple(w[:1])


def collect(L, lg):
    """(line-initial words with page, mid-line words) for one layout."""
    ls, mid = [], []
    for l in L:
        if l[0] != lg or l[4] or len(l[2]) < 3: continue
        if len(l[2][0]) >= 2: ls.append((l[1], tuple(l[2][0])))
        mid += [tuple(w) for w in l[2][1:-1] if len(w) >= 2]
    return ls, mid


def score(target, cands, V, rnd):
    """Per rep: candidate log-likelihood of the target rests; returns {cand: win share}, list of (identity - best other) gaps."""
    n = min(len(v) for v in cands.values()); pages = sorted({p for p, _ in target}); bypage = collections.defaultdict(list)
    for p, r in target: bypage[p].append(r)
    wins, gaps = collections.Counter(), []
    for _ in range(REPS):
        tr = [r for p in (rnd.choice(pages) for _ in pages) for r in bypage[p]]
        ll = {}
        for c, rests in cands.items():
            cnt = collections.Counter(rnd.sample(rests, n)); den = n + ALPHA * V
            ll[c] = sum(math.log((cnt[r] + ALPHA) / den) for r in tr) / max(len(tr), 1)
        best = max(ll, key=ll.get); wins[best] += 1
        return_id = ll.get("ID")
        if return_id is not None: gaps.append(return_id - max(v for c, v in ll.items() if c != "ID"))
    return {c: wins[c] / REPS for c in cands}, gaps


def test(ls, mid, tgt, rnd):
    """Rests of line-initial words with prefix tgt vs mid-line rests of every candidate prefix (identity keyed ID)."""
    byp = collections.defaultdict(list)
    for w in mid: byp[prefix(w)].append(w[len(prefix(w)):])
    cands = {("ID" if p == tgt else "".join(p)): v for p, v in byp.items() if len(v) >= MINC and len(p) and v}
    if "ID" not in cands: return None
    target = [(pg, w[len(tgt):]) for pg, w in ls if prefix(w) == tgt and len(w) > len(tgt)]
    V = len({w[len(prefix(w)):] for w in mid} | {r for _, r in target})
    win, gaps = score(target, cands, V, rnd)
    return len(target), win, gaps


def verdict(win):
    other = {c: v for c, v in win.items() if c != "ID"}; top = max(other, key=other.get)
    return f"stand-in for {top}" if other[top] >= WIN else "itself" if win.get("ID", 0) >= WIN else "mixed"


def fmt(win, k=3):
    return ", ".join(f"{'identity' if c == 'ID' else c} {v:.2f}" for c, v in sorted(win.items(), key=lambda x: -x[1])[:k])


def ci(g):
    g = sorted(g); return f"{statistics.mean(g):+.3f} ({g[int(.025 * len(g))]:+.3f} to {g[int(.975 * len(g)) - 1]:+.3f})"


def plant(L, src, dst, rnd):
    """Rewrite the first letter of line-initial src-words (non-first lines) to dst at a rate tripling dst's line-initial count."""
    ls = [l for l in L if not l[4] and len(l[2]) >= 3]
    na = sum(l[2][0][:1] == (src,) for l in ls); nb = sum(l[2][0][:1] == (dst,) for l in ls); p = min(1, 2 * nb / max(na, 1)); out = []
    for l in L:
        ws = list(l[2])
        if not l[4] and len(ws) >= 3 and ws[0][:1] == (src,) and len(ws[0]) >= 2 and rnd.random() < p: ws[0] = (dst,) + tuple(ws[0][1:])
        out.append((l[0], l[1], ws, l[3], l[4], l[5]))
    return out, p


def main(repo, bib, outp, plants, head="## T412a: is line-initial y another glyph's line-start form?\n", need_rate=False):
    rnd = random.Random(SEED)
    md = [head,
          f"Non-first paragraph lines with 3+ words; target = rests of line-initial words; candidates = mid-line prefixes with >= {MINC} "
          f"tokens, subsampled to equal size; {REPS} page-bootstrap reps; win share = share of reps a candidate predicts the target "
          "rests best (identity = the target's own prefix mid-line).\n"]
    LZ = lines(repo / FILES["ZL"]); ctl_rows, pos_ok, neg_ok = [], True, True
    for lang, (src, dst) in plants.items():
        ws = [tuple(w) for w in (clean(x) for x in bible_u(bib, lang)) if w]
        base = pour(LZ, ws)
        pl, p = plant(base, src, dst, random.Random(SEED))
        for lg in "AB":
            ls, mid = collect(pl, lg); n, win, gaps = test(ls, mid, (dst,), rnd); ok = win.get(src, 0) >= WIN and (p < 1 or not need_rate); pos_ok &= ok
            ctl_rows.append(f"| {lang} {lg}, planted {src} -> {dst} (rate {p:.2f}) | {dst} | {n} | {fmt(win)} | {ci(gaps)} | {'pass' if ok else 'FAIL'} |")
            ls, mid = collect(base, lg); cnt = collections.Counter(prefix(w) for _, w in ls)
            for t, k in sorted(cnt.items(), key=lambda x: -x[1]):
                if k < 100 or len(t) == 2: continue
                r = test(ls, mid, t, rnd)
                if r is None: continue
                n, win, gaps = r; v = verdict(win); fa = v.startswith("stand-in"); neg_ok &= not fa
                ctl_rows.append(f"| {lang} {lg}, no plant | {''.join(t)} | {n} | {fmt(win)} | {ci(gaps)} | {'FALSE ALARM' if fa else 'pass'} |")
            print(lang, lg, file=sys.stderr, flush=True)
    md += ["### Controls", "", "| Text | Target | Target words | Win shares (top 3) | Identity minus best other, mean (95%) | Control |",
           "|---|---|---:|---|---|---|"] + ctl_rows
    ok = pos_ok and neg_ok
    md.append(f"\nPositive control: {'pass' if pos_ok else 'FAIL'}. Negative control: {'pass' if neg_ok else 'FAIL'}.\n")
    res = {}; rows = []
    for k, f in FILES.items():
        L = LZ if k == "ZL" else lines(repo / f)
        for lg in "AB":
            ls, mid = collect(L, lg)
            for t in (("y",), ("d",), ("s",), ("t",)):
                r = test(ls, mid, t, rnd)
                if r is None: continue
                n, win, gaps = r; v = verdict(win); res[(k, lg, t)] = v
                rows.append(f"| {k} {lg} | {''.join(t)}{'' if t == ('y',) else ' (exploratory)'} | {n} | {fmt(win, 4)} | {ci(gaps)} | {v} |")
            print(k, lg, file=sys.stderr, flush=True)
    md += ["### Voynich" + ("" if ok else " (NOT SCORED: control failed; exploratory only)"), "",
           "| Text | Target | Target words | Win shares (top 4) | Identity minus best other, mean (95%) | Reading |", "|---|---|---:|---|---|---|"] + rows
    out = []
    for lg in "AB":
        a, b = res.get(("ZL", lg, ("y",))), res.get(("IT", lg, ("y",)))
        out.append(f"{lg}: {a if a == b else 'undecided (ZL ' + str(a) + ', IT2a ' + str(b) + ')'}")
    md.append(f"\nVerdict: {'control-failed' if not ok else '; '.join(out)}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]), PLANT)
