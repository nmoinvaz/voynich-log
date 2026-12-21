"""T434b2 (exploratory, designed after T434b was scored): is the Voynich's high F an artifact of the pours' width noise?

T434b's pours give line k the width (its Voynich length + U(0, mean word length + 1)). That extra noise is independent from
line to line, and F (room tracking by the last word) is attenuated by width noise the proxy can't see, so the pours' F may
be biased low against the Voynich's. Here the noise is varied: none (widths exactly the Voynich's line lengths), half, and
full (T434b). The fit rule is also run with 20 candidate spellings instead of 5, as a stronger fitter. Also reported: the
same slope for the penultimate word (its length on its start), where no mechanism expects room tracking. No decision rule.

Usage: t434b2_fill_checks.py REPO BIBLES WORK DL OUT_DIR
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402
import t434b_last_word_fill as B  # noqa: E402


def pour(L, stream, rnd, mode, un, k=5):
    mv = statistics.mean(len(w) for l in L for w in l["words"]); ms = statistics.mean(len(w) for w in stream[:20000])
    f = (ms + 1) / (mv + 1); freq = collections.Counter(stream); by = collections.defaultdict(list)
    for w, c in freq.items(): by[w[0]].append((w, c))
    out, j = [], 0
    for l in L:
        W = (T.width(l["words"]) + rnd.uniform(0, un * (mv + 1))) * f; cur, ln = [], -1; thr = rnd.uniform(0, 2 * (ms + 1))
        while True:
            w = stream[j % len(stream)]
            if mode == "threshold":
                if cur and W - ln < thr: break
                cur.append(w); ln += 1 + len(w); j += 1; continue
            if not cur or ln + 1 + len(w) <= W: cur.append(w); ln += 1 + len(w); j += 1; continue
            if mode == "greedy": break
            room = W - ln - 1; pool = by[w[0]]
            fits = [x for x in rnd.choices([x for x, _ in pool], [c for _, c in pool], k=k) if len(x) <= room]
            if not fits: break
            x = max(fits, key=len); cur.append(x); ln += 1 + len(x); j += 1
        out.append(cur)
    return out


def penult_rows(words, pages, tg):
    out = []
    for i, nb in tg:
        ws = words[i]
        if len(ws) < 3: continue
        z = len(ws[-2]); p = T.width(ws[:-1]) - z
        out.append((pages[i], z, p, sum(T.width(words[j]) for j in nb) / len(nb)))
    return out


if __name__ == "__main__":
    repo, bibles, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[5])
    streams = {"Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo), "Latin": T.bible_words(bibles, "Latin")}
    md = ["## T434b2 (exploratory): T434b's F under less width noise and a stronger fitter\n",
          "F as in T434b (last word's length on its start, within page, neighbors' mean length as width proxy). Penultimate: the same slope "
          "for the second-to-last word. Noise: the pour's extra width noise as a share of T434b's U(0, mean word length + 1).\n"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); tg = B.targets(L); pages = [l["page"] for l in L]; words = [l["words"] for l in L]; rnd = random.Random(B.SEED)
        sv = B.fstat(B.rows(words, pages, tg), rnd); spv = B.fstat(penult_rows(words, pages, tg), rnd)
        md += [f"### {v}\n", f"Voynich: F {B.fmt(sv)}; penultimate {B.fmt(spv)}.\n",
               "| Stream | Rule | Noise | F (95% CI) | Penultimate F |", "|---|---|---:|---|---|"]
        for name, st in streams.items():
            for mode, k in (("greedy", 5), ("threshold", 5), ("fit", 5), ("fit", 20)):
                for un in (0.0, 0.5, 1.0):
                    pw = pour(L, st, random.Random(B.SEED + len(name)), mode, un, k)
                    s = B.fstat(B.rows(pw, pages, tg), rnd); sp = B.fstat(penult_rows(pw, pages, tg), rnd)
                    md.append(f"| {name} | {mode}{' K=20' if k == 20 else ''} | {un:.1f} | {B.fmt(s)} | {B.fmt(sp)} |")
        md.append("")
    (outd / "t434b2.md").write_text("\n".join(md)); print("\n".join(md))
