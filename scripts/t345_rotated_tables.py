"""T345: progressive rotated tables stepped per letter. A stack of n tables, each the same strip of Voynich word types started at a
different index (table k starts k*step further along); each plaintext letter is enciphered with the next table in turn. Premise check:
can any setting give the Voynich's number of word types and its steep head of common words together?
Usage: t345_rotated_tables.py REPO BIBLES WORK DL OUT.md"""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t331_edge_chained as C  # noqa: E402
from scorecard import skeleton, structure  # noqa: E402
from t241_contest import plain_words  # noqa: E402
from t334_family_tables import junction_z  # noqa: E402

T = C.T
NS, STEPS, TOL = (1, 2, 3, 6, 13, 26, 52, 104, 208, 416), (1, 13, 26), .25


def profile(words):
    c = collections.Counter(words); n = sum(c.values())
    return len(c), sum(v for _, v in c.most_common(10)) / n, c.most_common(1)[0][1] / n


def encipher(letters, strip, rank, n, step, sk, restart):
    """Lay the enciphered words out like the Voynich: paragraph word counts and line widths from its skeleton."""
    out, i, k = [], 0, 0; L = len(strip)
    for pg in sk:
        page = []
        for nw, wd in pg:
            if restart: k = 0
            words = []
            for _ in range(nw):
                if i >= len(letters): break
                words.append(strip[(rank[letters[i]] + (k % n) * step) % L]); i += 1; k += 1
            lines, cur, cl = [], [], 0
            for w in words:
                if cur and cl + len(w) > wd: lines.append(cur); cur, cl = [], 0
                cur.append(w); cl += len(w)
            if cur: lines.append(cur)
            if lines: page.append(lines)
        if page: out.append(page)
    return out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5])
    letters = "".join(plain_words("German", bib, dl)); lf = collections.Counter(letters); rank = {x: r for r, (x, _) in enumerate(lf.most_common())}
    md = ["## T345: progressive rotated tables stepped per letter (premise check, exploratory)\n",
          f"German Bible letters ({len(lf)} letters; commonest '{lf.most_common(1)[0][0]}' {lf.most_common(1)[0][1] / len(letters):.1%}). Strip: the layout's Voynich "
          f"word types, commonest first. Table k maps the letter of frequency rank x to strip[x + k*step]; one table per letter, in turn. "
          f"A setting matches if types and top-10 share are both within {TOL:.0%} of the Voynich's.\n"]
    verdicts = {}
    for Lg in "AB":
        V = structure(Lg); sk = skeleton(V); vw = [w for pg in V for para in pg for ln in para for w in ln]
        strip = [w for w, _ in collections.Counter(vw).most_common()]; vt, v10, v1 = profile(vw)
        P = T.build(T.zl_lines(repo), Lg, T.headers(repo)); vj = junction_z(P, 3)
        md += [f"### Layout {Lg}: Voynich {len(vw):,} words, {vt:,} types, top-10 share {v10:.1%}, top word {v1:.1%}, junction z {vj:.1f}\n",
               "| Tables | Step | Restart per paragraph | Types | Top-10 share | Top word | Match | Junction z |", "|---:|---:|---|---:|---:|---:|---|---:|"]
        matches = []
        for n in NS:
            for step in STEPS:
                if n == 1 and step != 1: continue
                for restart in (False, True):
                    if n == 1 and restart: continue
                    TT = encipher(letters[:len(vw)], strip, rank, n, step, sk, restart); ws = [w for pg in TT for para in pg for ln in para for w in ln]
                    t, t10, t1 = profile(ws); ok = abs(t - vt) <= TOL * vt and abs(t10 - v10) <= TOL * v10
                    jz = f"{junction_z(C.as_paras(TT), 3):.1f}" if ok else "-"
                    if ok: matches.append((n, step, restart, float(jz)))
                    md.append(f"| {n} | {step} | {'yes' if restart else 'no'} | {t:,} | {t10:.1%} | {t1:.1%} | {'yes' if ok else 'no'} | {jz} |")
            print(f"{Lg} n {n} done", file=sys.stderr, flush=True)
        verdicts[Lg] = (matches, vj)
        md.append("")
    both = all(m for m, _ in verdicts.values()); junc = all(any(j >= .5 * vj for *_, j in m) for m, vj in verdicts.values())
    v = ("supported" if both and junc else "refuted (frequency profile matched, junction not)" if both
         else "refuted: no setting gives the Voynich's type count and its head of common words together")
    md.append(f"- Settings matching the frequency profile: A {len(verdicts['A'][0])}, B {len(verdicts['B'][0])}.\n- Verdict: {v}\n")
    outp.write_text("\n".join(md)); print("\n".join(md))
