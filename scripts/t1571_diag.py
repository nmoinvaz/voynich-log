"""T1571: where the row's `|` and the Volpiano barline differ for the lyric layer.
Usage: t1571_diag.py CHANT_CSV OUT"""
import random, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1571_recount import BASE, below_normal, exact_excess, load, mean_sd, one_run, pair_sets  # noqa: E402


def main(path, out):
    below_normal()
    chants = load(path, BASE)
    words = {line: tw for line, tw, _, _ in chants}
    code = {(p[2], p[3]): p for p in pair_sets(chants, BASE, "code")["bar"]}
    sets = pair_sets(chants, BASE, "stated")
    stated = {(p[2], p[3]): p for p in sets["bar"]}
    ref = exact_excess([p[0] for p in random.Random(1).sample(sets["none"], 11069)])
    lines = ["lyric excess in bits (MI minus exact expectation)",
             f"reference, 11,069 no-break pairs, seed 1: {ref:+.5f}"]
    groups = (("`|` and Volpiano barline", code.keys() & stated.keys()),
              ("Volpiano barline, no `|`", code.keys() - stated.keys()),
              ("`|`, no Volpiano barline", stated.keys() - code.keys()))
    for name, keys in groups:
        keys = sorted(keys)
        pairs = [(code.get(k) or stated[k])[0] for k in keys]
        lines.append(f"{name}: {len(keys)} pairs, excess {exact_excess(pairs):+.5f}")
        top = Counter(f"{words[line][i]} {words[line][i + 1]}" for line, i in keys).most_common(6)
        lines.append("  commonest: " + ", ".join(f"{w} ({c})" for w, c in top))

    # lyrics read from the text alone: Volpiano barlines play no part
    text = {"bar": sets["bar"], "none": []}
    for line, tw, bars, mw in chants:
        for i in range(len(tw) - 1):
            if i not in bars and mw[i + 1][0] <= {"bar"}:
                text["none"].append((((tw[i][-1], tw[i + 1][0])), None, line, i))
    for name, s in (("stated", sets), ("text only", text)):
        shares = [one_run(s, "bar", 0, k, range(5 * k, 5 * k + 5)) for k in range(200)]
        mean, sd = mean_sd(shares)
        lines.append(f"{name}: {len(s['bar'])} barline pairs, {len(s['none'])} no-break pairs, "
                     f"kept mean {mean:.2f} sd {sd:.2f} seed1 {one_run(s, 'bar', 0, 1, range(5)):.2f}, "
                     f"seeds below 60%: {sum(x < 60 for x in shares)}/200, "
                     f"at or above 99.6%: {sum(x >= 99.6 for x in shares)}/200")
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


main(*sys.argv[1:3])
