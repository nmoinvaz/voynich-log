"""T1571: the reviewed loader and retention against the recount, pair by pair.
Run only after the recount counts are pushed. Usage: t1571_compare.py REPO BIBLES WORK DL OUT"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1571_recount import BASE, below_normal, load, one_run, pair_sets  # noqa: E402

repo, bibles, work, dl, out = sys.argv[1:6]
sys.argv = [sys.argv[0], repo, bibles, work, dl]  # the reviewed imports read argv
import mx  # noqa: E402
import t117_122 as t117  # noqa: E402


def reviewed_pairs(pages, kind):
    want = {"bar": {"bar"}, "staff": {"sys"}, "none": {""}}[kind]
    return [(u0[-1], u1[0]) for p in pages for (_, u0), (b1, u1) in zip(p, p[1:]) if b1 in want]


def main():
    below_normal()
    al = t117.aligned_chants(Path(dl))
    lyr = [[(b, tuple(w)) for w, (b, _) in zip(tw, vw)] for tw, vw in al]
    mel = [[(b, tuple(mx.notes(x))) for b, x in vw] for _, vw in al]
    chants = load(Path(dl) / "cantus/csv/chant.csv", BASE)
    sets = pair_sets(chants, BASE, "code")
    lines = [f"aligned chants: reviewed {len(al)}, recount {len(chants)}"]
    words = sum(a[0] != c[1] or ["".join(mx.notes(x)) for _, x in a[1]] != [n for _, n in c[3]]
                for a, c in zip(al, chants))
    lines.append(f"chants whose words or notes differ: {words}")
    for layer, (name, pages) in enumerate((("lyrics", lyr), ("melody", mel))):
        for kind in ("bar", "staff", "none"):
            theirs, mine = reviewed_pairs(pages, kind), [p[layer] for p in sets[kind]]
            lines.append(f"{name} {kind}: reviewed {len(theirs)}, recount {len(mine)}, identical {theirs == mine}")
        for kind, tag in (("bar", "bar"), ("staff", "sys")):
            theirs, n = mx.retention(pages, {tag})
            mine = one_run(sets, kind, layer, 1, range(5))
            lines.append(f"{name} {kind} kept: reviewed {100 * theirs:.6f} ({n}), recount {mine:.6f}")
    planted = pair_sets(chants, dict(BASE, stack="all"), "code")["bar"]
    lines.append("negative control (bar kept beside a staff break), comparator says identical: "
                 f"{reviewed_pairs(lyr, 'bar') == [p[0] for p in planted]}")
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


main()
