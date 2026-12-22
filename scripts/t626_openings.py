"""T626. Compare line openings in two transcriptions of the same manuscript."""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from statistics import mean, pstdev
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t586_openings as ties
import t611_openings as starts
import t619_plume as plume
from nulls_hapax_confirm import lines_from
from t385_common import headers

GLYPHS = ("y", "t", "ch")
ZL_COUNTS = {
    "A": ((231, 704), (132, 342), (79, 2143)),
    "B": ((355, 972), (244, 595), (60, 3370)),
}
ZL_MI = {"A": 8.482316321772174, "B": 14.355989017173101}


def control(files, mutate):
    print("## T619 check\n\n| Reading | Matched slots | Gap in points | z |")
    print("|---|---:|---:|---:|")
    for name, path in files.items():
        strata, marks, following, _ = plume.sample(path)["single"]
        if mutate:
            marks = [1 - m for m in marks]
        gap = plume.score(strata["Frame + section + q"], marks, following)
        print(f"| {name} | {gap.slots} | {100*gap.gap:+.3f} | {gap.z:+.2f} |")
        if round(100*gap.gap, 3) != {"ZL3b": 8.192, "IT2a": 7.969}[name]:
            raise ValueError("T619 gap mismatch")


def adapt(rows, hdr, path):
    meta = starts.page_info(path)
    for lg in "AB":
        for para in ties.T.build(rows, lg, hdr):
            info = meta[para["page"]]
            for i, line in enumerate(para["lines"]):
                yield (lg, "first" if i == 0 else "later", info["hand"] or "?",
                       info["section"] or "?", line)


def shares(data, name):
    print(f"\n## {name}")
    index, total, opened, null, _ = starts.simulate(data)
    print("\n| Section | Paragraph lines | Initial | Open / total | Share | Null share | z |")
    print("|---|---|---|---:|---:|---:|---:|")
    out = {}
    for lg in "AB":
        for group in ("All", "Paragraph first", "Paragraph later"):
            for j, glyph in enumerate(GLYPHS):
                key = index[lg, group, glyph]
                n, k = opened[key], total[key]
                mu, sd = mean(null[key]), pstdev(null[key])
                z = f"{(n-mu)/sd:+.2f}" if sd else "—"
                print(f"| {lg} | {group} | {glyph} | {n}/{k} | {n/k:.3%} | {mu/k:.3%} | {z} |")
                if group == "All":
                    if name == "ZL3b" and (n, k) != ZL_COUNTS[lg][j]:
                        raise ValueError("T611 opening counts differ")
                    out[lg, glyph] = (n/k, n-mu)
    return out


def adjacent(rows, hdr, name):
    print("\n| Section | Pairs after removal | MI in bits | Null MI | MI z | Gallows O/E | Gallows z |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    scores, directed = {}, []
    for lg in "AB":
        d = ties.D(lg, rows, hdr)
        obs = d.counts(*d.pairs(d.order()), "F")
        null = d.stack("F", ties.NULL, ties.SEED)
        summary = ties.summarize(obs["diff"], null["diff"])
        scores[lg] = z = summary["mi_z"]
        if name == "ZL3b" and abs(z - ZL_MI[lg]) > 1e-8:
            raise ValueError("T586 opening MI differs")
        gal = ties.gallows_block(d, obs["all"], null["all"])["gal>gal"]
        print(f"| {lg} | {summary['N']} | {summary['mi']:.5f} | {summary['mi_null']:.5f} | "
              f"{z:.3f} | {gal['oe']:.3f} | {gal['z']:+.2f} |")
        cells, _, _ = ties.cell_table(d, obs["all"], null["all"])
        by_pair = {(c["x"], c["y"]): c for c in cells}
        for a, b in (("o", "q"), ("q", "ch"), ("q", "sh"), ("d", "q")):
            forward, reverse = by_pair[a, b], by_pair[b, a]
            directed.append(f"| {lg} | {a} → {b} | {forward['O']} | {forward['oe']:.3f} | {reverse['oe']:.3f} |")
        del null
    print("\n| Section | Above → below | Observed | Forward O/E | Reverse O/E |")
    print("|---|---|---:|---:|---:|")
    print(*directed, sep="\n")
    return scores


def main(repo, mutate):
    starts.vx.setup(repo, sys.argv[4])
    files = {k: repo / "voynich_20261028/data" / f"{k}-n.txt" for k in ("ZL3b", "IT2a")}
    print("# T626 · Second transcription of line openings\n")
    control(files, mutate)
    tables, scores, reports = {}, {}, []
    # Release the descriptive tables only when both T611 checks have passed.
    for name, path in files.items():
        rows, hdr = lines_from(path), headers(path)
        data = list(adapt(rows, hdr, path))
        if name == "ZL3b" and data != list(starts.sample(repo, path)):
            raise ValueError("ZL rows differ from T611")
        report = StringIO()
        with redirect_stdout(report):
            try:
                tables[name] = shares(data, name)
            except ValueError as exc:
                if str(exc) != "pooled control below 190":
                    raise
                diagnostic = report.getvalue().split("## Shuffled y controls")[-1].strip()
                print(f"\n## {name} shuffled y controls\n\n{diagnostic}", file=sys.__stdout__)
                raise
            scores[name] = adjacent(rows, hdr, name)

        reports.append(report.getvalue().rstrip())
    print("\n".join(reports))
    print("| Section | Measure | Relative change | Same side of null | Pass |")
    print("|---|---|---:|---|---|")
    checks = defaultdict(list)
    for lg in "AB":
        for glyph in GLYPHS:
            a, da = tables["ZL3b"][lg, glyph]
            b, db = tables["IT2a"][lg, glyph]
            change = b/a - 1
            same = da*db > 0
            passed = abs(change) <= .2 and same
            checks[glyph].append(passed)
            print(f"| {lg} | {glyph} | {change:+.2%} | {same} | {passed} |")
        passed = bool(scores["IT2a"][lg] >= 4)
        checks["MI"].append(passed)
        print(f"| {lg} | MI z ≥ 4 | — | — | {passed} |")
    verdict = ("Replicated" if all(map(all, checks.values())) else
               "Not replicated" if not all(map(any, checks.values())) else "Partial")
    print(f"\n{verdict}.")


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--mutate=flip" in sys.argv)
