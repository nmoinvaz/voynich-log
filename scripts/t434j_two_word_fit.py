"""T434j: does the scribe size the last two words of a line to the room, or only the last?

Scribe's process. T434b found the last word sized to the room left. T434b2 (exploratory) found the second-to-last word
tracking it too (P .150 / .130), above every Naibbe and Timm pour (at most .125), but Latin pours reach .16-.21, and the
slope grows with the spread of word lengths (Voynich SD 1.8, Naibbe and Timm 1.6, Latin 2.6). A last-word-only scribe
writes the second-to-last word as it comes; a scribe who sees the margin two words ahead spells it to leave a good room
for the last one. The direct control is the Voynich's own words, shuffled, poured into its own lines: same length spread,
no order.

Statistic. P = T434b's F computed for the second-to-last word: its length regressed on where it starts and on the
neighbors' mean width, within page; P = -beta(start). Lines as in T434b (not paragraph-final, P0, clean, no gap, at least
3 words, a full neighbor). 95% CI from 1,000 page-cluster bootstraps. The last word's F is reported alongside.

Pours (T434b2's: line k gets its Voynich width + U(0, u x (mean word length + 1)), u = 0 or 1, scaled to the stream).
Streams: the transcription's own words (tokens of clean P0 lines, shuffled), Naibbe, Timm. Last-word-only rules: greedy,
threshold, fit K=5 and fit K=20 (T434b's fit: when the next word does not fit, the longest fitting one of K spellings with
its first letter, drawn by frequency). Two-word planner (positive control): as fit K=20, and when the room left is between
one and two average words, the next word is respelled (itself or one of 20 same-first-letter spellings) to leave room for
one average word.

Falsifier: P no higher than the last-word-only pours of the Voynich's own words. Competing mechanism: general line
tightness from the last word's fit alone, which the own-word fit pours carry.

Controls (run first). Each stream's planner (u = 0) must give a P CI lower bound above its fit K=20 (u = 0) CI upper bound.
Bar B = the highest P point estimate of the own-word last-word-only pours (4 rules x 2 noise levels).

Decision rule (fixed before any Voynich number). Supported (the scribe sizes the last two words) if the Voynich's P CI
lower > B in both ZL and IT2a; refuted (only the last word is sized) if P CI upper < B in both; otherwise undecided.
Specificity: Timm's own full lines (T434t's set) scored the same way.

Label: exploratory. The Voynich's P was already seen in T434b2, on the same lines, so these are not untouched units. What
is new is the own-word control, computed and fixed with the rule before the Voynich was rescored.

Usage: t434j_two_word_fit.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434b_last_word_fill as B  # noqa: E402
import t434b2_fill_checks as B2  # noqa: E402

SEED = 4350


def plan_pour(L, stream, rnd, un, k=20):
    mv = statistics.mean(len(w) for l in L for w in l["words"]); ms = statistics.mean(len(w) for w in stream[:20000])
    f = (ms + 1) / (mv + 1); freq = collections.Counter(stream); by = collections.defaultdict(list)
    for w, c in freq.items(): by[w[0]].append((w, c))
    out, j = [], 0
    for l in L:
        W = (T.width(l["words"]) + rnd.uniform(0, un * (mv + 1))) * f; cur, ln = [], -1
        while True:
            w = stream[j % len(stream)]; room = W - ln - 1; pool = by[w[0]]
            if cur and ms + 1 <= room < 2 * (ms + 1):
                cand = [x for x in set(rnd.choices([x for x, _ in pool], [c for _, c in pool], k=k)) | {w} if len(x) <= room]
                if cand:
                    x = min(cand, key=lambda x: (abs(room - len(x) - 1 - ms), x)); cur.append(x); ln += 1 + len(x); j += 1; continue
            if not cur or len(w) <= room: cur.append(w); ln += 1 + len(w); j += 1; continue
            fits = [x for x in rnd.choices([x for x, _ in pool], [c for _, c in pool], k=k) if len(x) <= room]
            if not fits: break
            x = max(fits, key=len); cur.append(x); ln += 1 + len(x); j += 1
        out.append(cur)
    return out


def both(words, pages, tg, rnd):
    return B.fstat(B2.penult_rows(words, pages, tg), rnd), B.fstat(B.rows(words, pages, tg), rnd)


HDR = ["| Stream | Rule | Noise u | Lines | P, second-to-last (95% CI) | F, last (95% CI) |", "|---|---|---:|---:|---|---|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    md = ["## T434j: does the scribe size the last two words of a line to the room, or only the last?\n",
          "P = -slope of the second-to-last word's length on where it starts (within page, neighbors' width held); F = the same for the last "
          "word (T434b). 95% CIs from 1,000 page-cluster bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); tg = B.targets(L); pages = [l["page"] for l in L]; rnd = random.Random(SEED)
        own = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]; random.Random(SEED).shuffle(own)
        streams = {"own words": own, "Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo)}
        md += [f"### {v}: {len(tg)} lines\n"] + HDR; rows = {}
        for name, st in streams.items():
            for mode, k in (("greedy", 5), ("threshold", 5), ("fit", 5), ("fit", 20)):
                for un in (0.0, 1.0):
                    pw = B2.pour(L, st, random.Random(SEED + len(name)), mode, un, k)
                    sp, sf = both(pw, pages, tg, rnd); lab = f"{mode}{' K=20' if (mode == 'fit' and k == 20) else ''}"
                    rows[(name, lab, un)] = sp; md.append(f"| {name} | {lab} | {un:.0f} | {sp['n']} | {B.fmt(sp)} | {B.fmt(sf)} |")
            pw = plan_pour(L, st, random.Random(SEED + len(name)), 0.0)
            sp, sf = both(pw, pages, tg, rnd); rows[(name, "plan", 0.0)] = sp
            md.append(f"| {name} | two-word planner | 0 | {sp['n']} | {B.fmt(sp)} | {B.fmt(sf)} |")
        ok = all(rows[(n, "plan", 0.0)]["lo"] > rows[(n, "fit K=20", 0.0)]["hi"] for n in streams)
        bar = max(s["F"] for (n, lab, un), s in rows.items() if n == "own words" and lab != "plan")
        res[(v, "ctrl")] = ok; res[(v, "bar")] = bar
        md.append(f"\nControls ({v}): planner above fit K=20 in all three streams: {'pass' if ok else 'FAIL'}. Bar B (own words, last-word-only) = {bar:+.3f}.\n")
        if phase == "controls" or not ok: continue
        sp, sf = both([l["words"] for l in L], pages, tg, rnd); res[(v, "V")] = sp
        md += HDR + [f"| Voynich {v} | as written | | {sp['n']} | {B.fmt(sp)} | {B.fmt(sf)} |"]
        for lay in ("A", "B"):
            sub = [(i, nb) for i, nb in tg if L[i]["lang"] == lay]; a, b = both([l["words"] for l in L], pages, sub, rnd)
            md.append(f"| Voynich {v}, {lay} | as written | | {a['n']} | {B.fmt(a)} | {B.fmt(b)} |")
        md.append("")
    if phase != "controls":
        tl = T.timm_lines(repo); n = len(tl); tp = [i // 29 for i in range(n)]; full = [bool(l) and len(" ".join(l)) >= 53 for l in tl]
        ttg = [(i, [j for j in (i - 1, i + 1) if 0 <= j < n and tp[j] == tp[i] and full[j]]) for i in range(n) if full[i] and len(tl[i]) >= 3]
        ttg = [(i, nb) for i, nb in ttg if nb]; sp, sf = both(tl, tp, ttg, random.Random(SEED))
        md += ["### Specificity: Timm's own full lines\n"] + HDR + [f"| Timm own lines | generator | | {sp['n']} | {B.fmt(sp)} | {B.fmt(sf)} |", ""]
        verdict = "control-failed"
        if all(res[(v, "ctrl")] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["lo"] > res[(v, "bar")] for v in ("ZL", "IT2a")): verdict = "supported: the scribe sizes the last two words"
            elif all(res[(v, "V")]["hi"] < res[(v, "bar")] for v in ("ZL", "IT2a")): verdict = "refuted: only the last word is sized"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434j_controls.md" if phase == "controls" else "t434j.md")).write_text("\n".join(md)); print("\n".join(md))
