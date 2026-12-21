"""T413e: do the transcribers' doubtful readings come in a re-dipping rhythm?
Scribe's process: a quill holds ink for a stretch of writing; the strokes thin out before each dip and turn dark after it. Faint
strokes are what a transcriber marks as unreadable ('?') or as two possible readings ([a:b]). If faintness drives the doubt marks, they
fall at a steady spacing along the written stream (one dip cycle apart), across line breaks.
Falsifier: the spacing of doubt marks between lines shows no period beyond what each line's own pattern gives.
Events: in paragraph text, every '?' and every alternative reading [a:b] or [a|b] is one event at its character position (EVA letters
counted; '?' counts as one; {..} contents and @nnn; rare glyphs counted; spaces not). Events within 2 characters on one line merge.
Pairs: two events of one paragraph on different lines, 1-240 characters apart along the stream. R(P) = |sum exp(2 pi i d / P)|^2 / pairs
for P = 20, 22, ..., 120. Null (500 draws): each line's events keep their relative place in a line but move to another line of the
paragraph (patterns permuted among lines), so line-edge clusters stay. S = max over P of R(P) / its null mean; p = share of null
draws with S at least the observed (their own S computed the same way).
Controls, the same events count per paragraph, scored with the same null: dip processes (cycles of 35 or 70 characters, sd 15%, random
phase; events only in the last fifth of a cycle) must give p <= .01; events uniform along the paragraph and events in the last 15% of
their line (line-edge damage, no rhythm) must give p > .05.
Rule, fixed before running. Per transcription: control-failed if any of its controls fails. ZL ('?' and alternative readings):
periodic if p <= .01, none if p > .05, else undecided. IT2a marks only '?': scored the same way if its own controls pass;
the verdict needs both transcriptions when both pass, else rests on ZL and says so.
Usage: t413e_ink_dip.py REPO BIBLES WORK DL OUT.md"""
import cmath, collections, math, random, re, sys
from pathlib import Path

LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
PS = list(range(20, 121, 2)); NNULL, SEED, MAXD = 500, 413, 240


def parse(path):
    """Paragraphs as lists of lines; a line is (length in characters, [event positions])."""
    paras, cur = [], []
    for raw in open(path, encoding="utf-8"):
        m = LOC.match(raw)
        if not m: continue
        t = m[4]; start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"<![^>]*>", "", t); t = re.sub(r"<[^>]*>", "", t)
        pos, ev, i = 0, [], 0
        while i < len(t):
            c = t[i]
            if c == "[":
                j = t.find("]", i); body = t[i + 1:j]
                if ":" in body or "|" in body:
                    a = re.split(r"[:|]", body)[0]; ev.append(pos); pos += max(1, len(re.findall(r"[a-z?]|@\d+;", a)))
                else: pos += len(re.findall(r"[a-z?]|@\d+;", body))
                i = j + 1; continue
            if c == "@":
                j = t.find(";", i); pos += 1; i = j + 1; continue
            if c == "?": ev.append(pos); pos += 1
            elif "a" <= c <= "z": pos += 1
            i += 1
        merged = []
        for e in ev:
            if not merged or e - merged[-1] > 2: merged.append(e)
        if start and cur: paras.append(cur); cur = []
        cur.append((pos, merged))
        if end: paras.append(cur); cur = []
    if cur: paras.append(cur)
    return [p for p in paras if len(p) >= 2]


def pairs_of(P):
    """Cross-line pair distances for a paragraph given as [(len, events)]."""
    off, o, pts = [], 0, []
    for k, (n, ev) in enumerate(P):
        pts += [(k, o + e) for e in ev]; o += n
    return [abs(b - a) for i, (ka, a) in enumerate(pts) for kb, b in pts[i + 1:] if ka != kb and 0 < abs(b - a) <= MAXD]


EXP = [[cmath.exp(2j * math.pi * d / p) for p in PS] for d in range(MAXD + 1)]


def R(ds):
    if not ds: return [0.0] * len(PS)
    c = collections.Counter(ds); n = len(ds)
    return [abs(sum(v * EXP[d][k] for d, v in c.items())) ** 2 / n for k in range(len(PS))]


def permuted(P, r):
    pats = [[e / max(n, 1) for e in ev] for n, ev in P]; r.shuffle(pats)
    return [(n, sorted(min(n - 1, int(x * n)) for x in pat)) for (n, _), pat in zip(P, pats)]


def score(paras, r):
    obs = R([d for p in paras for d in pairs_of(p)])
    null = [R([d for p in paras for d in pairs_of(permuted(p, r))]) for _ in range(NNULL)]
    mean = [sum(x[k] for x in null) / NNULL or 1e-12 for k in range(len(PS))]
    S = lambda v: max(v[k] / mean[k] for k in range(len(PS)))
    so = S(obs); ns = [S(v) for v in null]; kbest = max(range(len(PS)), key=lambda k: obs[k] / mean[k])
    npairs = sum(len(pairs_of(p)) for p in paras)
    return so, (1 + sum(x >= so for x in ns)) / (NNULL + 1), PS[kbest], npairs


def synth(paras, r, kind, P0=None):
    out = []
    for P in paras:
        k = sum(len(ev) for _, ev in P); tot = sum(n for n, _ in P)
        if kind == "dip":
            faint, x = [], -r.uniform(0, P0)
            while x < tot:
                L = max(5.0, r.gauss(P0, .15 * P0)); faint += [i for i in range(int(x + .8 * L), int(x + L)) if 0 <= i < tot]; x += L
            cand = faint or list(range(tot))
        elif kind == "uniform": cand = list(range(tot))
        else:
            cand, o = [], 0
            for n, _ in P: cand += [o + i for i in range(int(.85 * n), n)]; o += n
        picks = sorted(r.sample(cand, min(k, len(cand)))) if cand else []
        lines, o = [], 0
        for n, _ in P:
            lines.append((n, [x - o for x in picks if o <= x < o + n])); o += n
        out.append(lines)
    return out


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    md = ["## T413e: do doubtful readings follow a re-dipping rhythm?\n",
          f"Cross-line pairs of doubt events up to {MAXD} characters apart; R(P) for P {PS[0]}-{PS[-1]}; null permutes line patterns "
          f"within the paragraph ({NNULL} draws). S = max R(P) / null mean.\n",
          "| Transcription | Text | Events | Pairs | S | Best P | p |", "|---|---|---:|---:|---:|---:|---:|"]
    calls = {}
    for k, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
        paras = parse(repo / f"voynich_20261028/data/{f}.txt"); nev = sum(len(ev) for p in paras for _, ev in p)
        ok = True
        for name, kind, P0, want in (("dip cycle 35", "dip", 35, "pos"), ("dip cycle 70", "dip", 70, "pos"),
                                     ("uniform", "uniform", None, "neg"), ("line ends", "edge", None, "neg")):
            S, p, best, npr = score(synth(paras, random.Random(SEED + len(name)), kind, P0), r)
            md.append(f"| {k} | control: {name} | {nev} | {npr} | {S:.2f} | {best} | {p:.4f} |"); print(md[-1], file=sys.stderr, flush=True)
            if (want == "pos" and p > .01) or (want == "neg" and p <= .05): ok = False
        S, p, best, npr = score(paras, r)
        md.append(f"| {k} | Voynich | {nev} | {npr} | {S:.2f} | {best} | {p:.4f} |"); print(md[-1], file=sys.stderr, flush=True)
        calls[k] = (ok, "periodic" if p <= .01 else "none" if p > .05 else "undecided")
        md.append(f"| {k} | controls | | | | | {'pass' if ok else 'FAIL'} |")
    zok, zc = calls["ZL"]; iok, ic = calls["IT2a"]
    if not zok: v = "control-failed"
    elif iok: v = zc if zc == ic else "undecided"
    else: v = zc + " (ZL alone; IT2a controls failed)"
    md += ["", f"Calls: ZL {zc} (controls {'pass' if zok else 'FAIL'}), IT2a {ic} (controls {'pass' if iok else 'FAIL'}).", f"Verdict: {v}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
