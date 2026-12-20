"""T142 closing formula word; T143 per-glyph line-start avoidance. Usage: t142_143.py REPO BIBLES WORK DL"""
import random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); Z = zl_lines(Path(sys.argv[1]))
    print("## T142: commonest paragraph-final word types\n\n| Language | Word | Paragraph-final | Share | Other line ends | Share | Ratio |\n|---|---|---:|---:|---:|---:|---:|")
    for L in "AB":
        fin = ["".join(w[-1]) for lg, _, w, _, en in Z if lg == L and en]; oth = ["".join(w[-1]) for lg, _, w, _, en in Z if lg == L and not en]
        cf, co = Counter(fin), Counter(oth)
        for wd, v in cf.most_common(5):
            print(f"| {L} | {wd} | {v} | {v / len(fin):.1%} | {co[wd]} | {co[wd] / len(oth):.1%} | {(v / len(fin)) / max(co[wd] / len(oth), 1e-9):.2f} |")
    print("\n## T143: same-first-glyph pairs on adjacent lines, by glyph\n\n| Language | Glyph | Observed | Expected | Ratio | Share of missing pairs |\n|---|---|---:|---:|---:|---:|")
    for L in "AB":
        pl = [ls for ls in (mx.lines([p]) for p in mx.voynich_text(L)) if len(ls) >= 4]
        def count(p):
            c = Counter()
            for ls in p:
                for a, b in zip(ls, ls[1:]):
                    if a[0][0] == b[0][0]: c[a[0][0]] += 1
            return c
        obs = count(pl); rnd = random.Random(8); exp = Counter()
        for _ in range(200): exp.update(count([rnd.sample(ls, len(ls)) for ls in pl]))
        exp = {g: v / 200 for g, v in exp.items()}; miss = sum(max(0, exp[g] - obs[g]) for g in exp)
        rows = sorted((g for g in exp if exp[g] >= 30), key=lambda g: -exp[g])
        for g in rows:
            print(f"| {L} | {g} | {obs[g]} | {exp[g]:.1f} | {obs[g] / exp[g]:.2f} | {max(0, exp[g] - obs[g]) / miss:.0%} |")
        print(f"| {L} | all | {sum(obs.values())} | {sum(exp.values()):.1f} | {sum(obs.values()) / sum(exp.values()):.2f} | 100% |")
