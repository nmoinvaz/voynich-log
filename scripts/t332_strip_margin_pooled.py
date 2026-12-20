"""T332: T329 with A and B pooled into one test for power. Each language strips openings with its own vocabulary and plants its own
controls; pairs are tagged by language so strata and self-pair checks stay within a language.
Usage: t332_strip_margin_pooled.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t329_strip_margin as M  # noqa: E402

T = M.T


def tag(pairs, lang): return [((lang,) + i, a, (lang,) + j, b, (lang,) + s) for i, a, j, b, s in pairs]


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); rows = T.zl_lines(repo); hdr = T.headers(repo)
    br, pos, neg = [], [], [[] for _ in range(M.NEG)]
    for lang in "AB":
        P = T.build(rows, lang, hdr); voc = M.vocab(P); b = M.breaks(P, voc); glyphs = [x[3][0] for x in b]; br += tag(b, lang)
        pos += tag(M.planted(P, voc, len(b), glyphs, 11, False), lang)
        for s in range(M.NEG): neg[s] += tag(M.planted(P, voc, len(b), glyphs, 20 + s, True), lang)
    zp = M.score(pos, 1, 3)["z"]; zn = [M.score(n, 1, 3)["z"] for n in neg]; v = M.score(br, 1, 5); w = M.score(br, 0, 5)
    ok = zp >= M.THRESH and sum(z >= M.THRESH for z in zn) <= 1
    md = ["## T332: T329 strip-margin test, A and B pooled\n", "Rule, stripping, statistic and null as T329; A and B pairs pooled, strata kept within a language.\n",
          "| Text | Pairs | z stripped | z whole word |", "|---|---:|---:|---:|", f"| planted (junction under a glued glyph) | {len(pos)} | {zp:.2f} | {M.score(pos, 0, 3)['z']:.2f} |"]
    md += [f"| negative, seed {s + 1} | {len(neg[s])} | {z:.2f} | - |" for s, z in enumerate(zn)]
    md += [f"| Voynich A+B | {v['n']} | {v['z']:.2f} | {w['z']:.2f} |", "",
           f"- Controls: planted {zp:.2f} (needs >= {M.THRESH}); negatives >= {M.THRESH}: {sum(z >= M.THRESH for z in zn)}/{M.NEG} (allowed 1) -> {'pass' if ok else 'FAIL'}",
           f"- Verdict: {'control-failed' if not ok else 'supported: the junction runs on under the added margin glyph' if v['z'] >= M.THRESH else 'refuted: no junction under the stripped margin glyph'}\n"]
    print("\n".join(md))
