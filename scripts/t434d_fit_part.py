"""T434d: when the last word is fitted to the room, which part gives way, its body or its closing unit?

Scribe's process. T434b found that a line's last word is shorter the later it starts, beyond greedy filling, and T434r
that the line-final m alone doesn't make it. A scribe short of room can (a) cut or swap only the word's end, as Latin
scribes suspend an ending at the margin, keeping the body; or (b) write a different, shorter spelling as a whole (the
homophone choice), so the body shrinks too. Voynich words split into a body and a closing unit (STRUCTURE item 10;
t419b_paradigms.split_voy: closer = optional a/o, i's, then n r l m s g, or y).

Statistic. Lines and regressors as in T434b. F_c = -beta(start) for the closer's length, F_b = -beta(start) for the
body's length (a word without a closer has closer length 0); S = F_c / (F_b + F_c), the closer's share of the room
tracking. 95% CI from 1,000 page bootstraps (both slopes on the same draws).

Falsifier. S at the whole-spelling references' level (end-fit refuted) or at the closer-fit level (whole-spelling
refuted). Competing mechanism: the general tightness of lines (T434b2: the penultimate word also tracks its start) splits
between body and closer by their usual variances; both references carry it, since they are poured into the same lines.

Controls (run first). Naibbe and Timm poured into the Voynich's lines (T434a widths), with two fit rules when the next word
does not fit: whole (T434b: the longest fitting of 5 same-first-glyph words drawn by frequency) and closer (keep the next
word's body, pick the longest fitting of 5 closers drawn by frequency from the source's closers; break if none fits).
Controls pass if, for each generator, the closer-fit S CI lower bound exceeds the whole-fit S CI upper bound.

Decision rule (fixed before any Voynich number). M = midpoint of the mean whole-fit S and the mean closer-fit S (Naibbe,
Timm). Supported (the closer gives way) if the Voynich's S CI lower bound > M in both ZL and IT2a; refuted (the whole
spelling gives way) if the CI upper bound < M in both; otherwise undecided. Also reported: the same split for the
penultimate word (no margin), and S in Timm's own lines.

Usage: t434d_fit_part.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402
import t434b_last_word_fill as B  # noqa: E402
from t419b_paradigms import split_voy  # noqa: E402

NBOOT, SEED, K = 1000, 4344, 5


def parts(w):
    b, c = split_voy(w); return len(b), 0 if c == "-" else len(c)


def rows2(words, pages, tg, pos=-1):
    rb, rc = [], []
    for i, nb in tg:
        ws = words[i]
        if len(ws) < 3: continue
        w = ws[pos]; lb, lc = parts(w); p = T.width(ws[:len(ws) + pos + 1]) - len(w); wp = sum(T.width(words[j]) for j in nb) / len(nb)
        rb.append((pages[i], lb, p, wp)); rc.append((pages[i], lc, p, wp))
    return rb, rc


def sstat(rb, rc, rnd):
    mb, mc = A.page_mats(rb, cols=(1, 2)), A.page_mats(rc, cols=(1, 2))
    fb, fc = -A.fit(mb)[0], -A.fit(mc)[0]; bs = []
    for _ in range(NBOOT):
        ix = [rnd.randrange(len(mb)) for _ in mb]
        b, c = -A.fit([mb[i] for i in ix])[0], -A.fit([mc[i] for i in ix])[0]
        if b + c: bs.append(c / (b + c))
    bs.sort()
    return dict(n=len(rb), Fb=fb, Fc=fc, S=fc / (fb + fc), lo=bs[int(.025 * len(bs))], hi=bs[int(.975 * len(bs)) - 1])


def closer_pour(L, stream, rnd):
    mv = statistics.mean(len(w) for l in L for w in l["words"]); ms = statistics.mean(len(w) for w in stream[:20000])
    f = (ms + 1) / (mv + 1); cc = collections.Counter(c for c in (split_voy(w)[1] for w in stream) if c != "-")
    cl, cw = list(cc), list(cc.values()); out, j = [], 0
    for l in L:
        W = (T.width(l["words"]) + rnd.uniform(0, mv + 1)) * f; cur, ln = [], -1
        while True:
            w = stream[j % len(stream)]
            if not cur or ln + 1 + len(w) <= W: cur.append(w); ln += 1 + len(w); j += 1; continue
            room = W - ln - 1; b = split_voy(w)[0]
            fits = [b + c for c in rnd.choices(cl, cw, k=K) if len(b) + len(c) <= room and b + c]
            if not fits: break
            x = max(fits, key=len); cur.append(x); ln += 1 + len(x); j += 1
        out.append(cur)
    return out


def fmt(s): return f"{s['S']:.3f} ({s['lo']:.3f} to {s['hi']:.3f})"


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    streams = {"Naibbe": T.naibbe_words(repo), "Timm": T.timm_words(repo)}
    md = ["## T434d: which part of the fitted last word gives way, body or closer?\n",
          "S = F_closer / (F_body + F_closer): the closer's share of the last word's room tracking (T434b's F split by part). 95% CI from "
          "1,000 page bootstraps.\n"]
    res = {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); tg = B.targets(L); pages = [l["page"] for l in L]; rnd = random.Random(SEED)
        md += [f"### {v}\n", "| Text | Fit rule | Lines | F body | F closer | S (95% CI) |", "|---|---|---:|---:|---:|---|"]
        for name, st in streams.items():
            for mode in ("whole", "closer"):
                r2 = random.Random(SEED + len(name)); pw = B.fit_pour(L, st, r2) if mode == "whole" else closer_pour(L, st, r2)
                s = sstat(*rows2(pw, pages, tg), rnd); res[(v, name, mode)] = s
                md.append(f"| {name} poured | {mode} | {s['n']} | {s['Fb']:+.3f} | {s['Fc']:+.3f} | {fmt(s)} |")
        ok = all(res[(v, n, "closer")]["lo"] > res[(v, n, "whole")]["hi"] for n in streams)
        M = (statistics.mean(res[(v, n, "whole")]["S"] for n in streams) + statistics.mean(res[(v, n, "closer")]["S"] for n in streams)) / 2
        res[(v, "ctrl")] = (ok, M); md.append(f"\nControls ({v}): {'pass' if ok else 'FAIL'}; bar M {M:.3f}.\n")
        if phase == "controls" or not ok: continue
        words = [l["words"] for l in L]; s = sstat(*rows2(words, pages, tg), rnd); res[(v, "V")] = s
        sp = sstat(*rows2(words, pages, tg, pos=-2), rnd)
        md += ["| Voynich | Word | Lines | F body | F closer | S (95% CI) |", "|---|---|---:|---:|---:|---|",
               f"| Voynich {v} | last | {s['n']} | {s['Fb']:+.3f} | {s['Fc']:+.3f} | {fmt(s)} |",
               f"| Voynich {v} | penultimate (no margin) | {sp['n']} | {sp['Fb']:+.3f} | {sp['Fc']:+.3f} | {fmt(sp)} |"]
        for lay in "AB":
            sub = [(i, nb) for i, nb in tg if L[i]["lang"] == lay]; s2 = sstat(*rows2(words, pages, sub), rnd)
            md.append(f"| Voynich {v} | last, {lay} | {s2['n']} | {s2['Fb']:+.3f} | {s2['Fc']:+.3f} | {fmt(s2)} |")
        md.append("")
    if phase != "controls":
        tl = T.timm_lines(repo); tp = [i // 29 for i in range(len(tl))]
        ttg = [(i, [j for j in (i - 1, i + 1) if 0 <= j < len(tl) and tp[j] == tp[i] and tl[j]]) for i in range(len(tl)) if len(tl[i]) >= 3]
        st = sstat(*rows2(tl, tp, [(i, nb) for i, nb in ttg if nb]), random.Random(SEED))
        md += ["| Timm, own lines | | Lines | F body | F closer | S |", "|---|---|---:|---:|---:|---|",
               f"| Timm | last | {st['n']} | {st['Fb']:+.3f} | {st['Fc']:+.3f} | {fmt(st)} |", ""]
        verdict = "control-failed"
        if all(res[(v, "ctrl")][0] for v in ("ZL", "IT2a")):
            if all(res[(v, "V")]["lo"] > res[(v, "ctrl")][1] for v in ("ZL", "IT2a")): verdict = "supported: the closer gives way"
            elif all(res[(v, "V")]["hi"] < res[(v, "ctrl")][1] for v in ("ZL", "IT2a")): verdict = "refuted: the whole spelling gives way"
            else: verdict = "undecided"
        md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / ("t434d_controls.md" if phase == "controls" else "t434d.md")).write_text("\n".join(md)); print("\n".join(md))
