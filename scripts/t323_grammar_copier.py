"""T323: the T287 near-the-pen copier (T289 best settings, L 60, v 0.8) with every edit checked against a word grammar learned from Voynich A:
an edited form is kept only if each of its glyph pairs (word start and end included) occurs at least twice in A words; up to 10 tries, else
the source word is kept unedited. Does B's real-word share reach 80% while the drift holds?
Usage: t323_grammar_copier.py REPO BIBLES WORK DL"""
import collections, json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t280_s79_pages import row  # noqa: E402
from t286_near_pen import fabriquer  # noqa: E402
from t287_retune import drift_miss  # noqa: E402
from t289_fuse import BEST  # noqa: E402

VV, L, SEEDS, TRIES = 0.8, 60, (21, 22, 23), 10


def grammar(words):
    c = collections.Counter(p for w in words for p in zip(("^",) + w, w + ("$",)))
    ok = {p for p, n in c.items() if n >= 2}
    return lambda s: all(p in ok for p in zip(("^",) + tuple(vx.glyphs(s)), tuple(vx.glyphs(s)) + ("$",)))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv; F3.B.N_MEL = 8
    fits = grammar([tuple(vx.glyphs(w)) for p in vx.voynich_pages("A") for w in p]); stats = collections.Counter()

    def checked(w, r):
        for _ in range(TRIES):
            x = LOCAL(w, r)
            if fits(x): stats["accepted"] += 1; return x
        stats["kept source"] += 1; return w
    mep, res, VOC = F2.section("B", BEST["reserve"]); V = F3.B.voynich("ZL", "B"); rv = row("Voynich B", V)
    md = ["## T323: near-the-pen copier with edits bound to a word grammar learned from A\n",
          f"T287 copier, T289 best settings, L {L}, v {VV}. Grammar: every glyph pair of the edited word (start and end included) seen at least twice "
          f"in Voynich A; up to {TRIES} tries per edit, else the source word is kept. Real-word share: tokens that are Voynich B forms.\n",
          "| Copier | Seed | Real-word share | Real forms (types) | Page style | Rise | Drift misses |", "|---|---:|---:|---:|---:|---:|---|"]
    out = {}
    for name, ret in (("unbound (T287)", LOCAL), ("grammar-bound", checked)):
        F1.retoucher = ret; out[name] = []
        for g in SEEDS:
            p = fabriquer(F1, mep, res, BEST, g, VV, L); fl = [w for pg in p for l in pg for w in l]; r = row(f"{name} {g}", p); dm, _ = drift_miss(r, rv)
            share, forms = sum(w in VOC for w in fl) / len(fl), sum(w in VOC for w in set(fl)) / len(set(fl)); out[name].append((share, dm))
            md.append(f"| {name} | {g} | {share:.1%} | {forms:.1%} | {r['style']:.2f} | {r['rise']:+.2f} | {', '.join(dm) or '-'} |")
    F1.retoucher = LOCAL
    gb, ub = out["grammar-bound"], out["unbound (T287)"]; ms, mu = statistics.mean(s for s, _ in gb), statistics.mean(s for s, _ in ub)
    held = {k: sum(k not in d for _, d in gb) for k in ("page style", "rise", "curve")}; dr = all(v >= 2 for v in held.values())
    verdict = ("supported" if ms >= .80 and dr else "partial: real words up by 10+ points with the drift kept, short of 80%" if ms - mu >= .10 and dr
               else "refuted: a grammar check on edits does not bring the copier's words near the Voynich's")
    md += ["", f"- Voynich B reference: page style {rv['style']:.2f}, rise {rv['rise']:+.2f}. Edits accepted {stats['accepted']:,}, sources kept {stats['kept source']:,}.",
           f"- Mean real-word share: unbound {mu:.1%}, grammar-bound {ms:.1%}. Drift bars held (grammar-bound): page style {held['page style']}/3, rise {held['rise']}/3, curve {held['curve']}/3.",
           "- Rule, fixed before the run: supported if the grammar-bound mean real-word share is >= 80% and each drift bar holds in >= 2 of 3 seeds; "
           "partial if the share rises by >= 10 points over unbound with the drift held; else refuted.", f"- Verdict: {verdict}\n"]
    print("\n".join(md))
