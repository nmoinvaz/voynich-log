"""Freeze the scope and fingerprint the inspected sources without importing producers."""
import ast
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "results/t917"

TRACE = """661|sorted|t661_load t644_position t661_runs t661_sampler|series uses paragraph order from load. enumerate_trails sorts distinct successors. Sampler sorts queues by key and each destination list. LINKS only tests membership. GC also decides through the same sampler.
667|ordered|t667_length t663_lines t663_length|report takes lines in section and locus order. page_ci assigns a page its first occurrence index via setdefault and draws integer indices. A and B share this rule.
672|ordered|fold|voynich appends lines to pages on first encounter. judge draws indices into page accumulators in that order. F750 only. The page fold F751 stopped at its gate.
678|ordered|t678_hands t328_gap_junction t374_end_knows t375_final_forms t389_panel|side groups positions in token order by head. shuffled visits groups in first occurrence order. The glyph set is sorted. bootstrap sorts page keys before choice.
681|ordered|t681_gaps t659_final t663_lines|ZL against GC. inventory appends matched keys by section and ZL locus order. Other reading is a lookup. Margins appends mobile rows in that order for shuffle.
688|ordered|t688_slope t687_slope t663_lines t663_length|measure uses page_ci on filtered line lists. Text sets only select keys and validate coverage. Page indices follow first occurrence and each interval resets the seed.
697|ordered|t697_second t688_slope t687_slope t663_lines t663_length|report filters the frozen lists through matched. Both page_ci calls and their difference use first occurrence. DECIDING is sorted for the call.
700|ordered|t700_hands t434_load t434a_lookahead t434b_last_word_fill t383_context|Only F clears the hand gate. Layout.target_idx filters line order. page_mats appends by first eligible page occurrence. fstat draws matrix indices. G uses the same grouping. Item 9 strata follow token order and use sets for counts.
702|sorted|t702_rho t658_screen|by_page sorts distinct page names. rho_interval draws integer counts on the common row axis. Pair columns are frozen before scoring.
704|ordered|t704_first t663_lines t663_length|annotate and adjust retain the block stream. summarize calls page_ci in sample order. The page set gives only the displayed size.
705|sorted|t705_break t644_position|breaks follows paragraph order. strata appends to lower and upper lists then sorts stratum keys. exchanged shuffles the lower list in that order.
707|sorted|t707_position|blind sorts language and section keys and both lists before exchange. score assigns page indices by sorted page name before sampling weights. Links are membership tests.
708|sorted|t708_glance t357_null_audit t328_gap_junction t702_rho t705_break|collect builds d0 pairs in line order. prepare sorts the page union for rho_interval. strata sorts keys before null_of shuffles lower values. The random other-line comparison is outside d0.
711|ordered|t711_gaps t704_first t663_lines t680_spaces|samples iterates blocks in source order. pools appends events by first eligible page occurrence. draw and interval use this order. Separator offsets only test membership. GC uses the same path."""
SKIP = """662 gate failed
663 gate failed
665 ordinary manuscripts only. ZL is a control
670 gate failed
671 coords.rhythm uses an analytic shuffle expectation. Random names occur only in the gazetteer
680 GC decides. ZL is a reproduction and secondary comparison
682 no scored result
684 dropped before scoring
685 exact primary tails. Random draws only in the power check
686 synthetic only
687 gate failed
695 generated text only
710 generated text only"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def save(name, header, rows):
    stream = StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    path = OUT / (name + ".csv")
    b = stream.getvalue().encode()
    if "--verify" in sys.argv:
        require(b == path.read_bytes(), "replay " + name)
    else:
        path.write_bytes(b)


def draw(rows, canonical):
    pool = sorted(rows) if canonical else rows
    return Random(917).choice(pool)[1]


def check_units(rows, alt):
    require(Counter(rows) == Counter(alt), "sample multiset changed")


def gate():
    rows = list(zip("abcd", (0, 0, 1, 1)))
    back = rows[::-1]
    check_units(rows, back)
    require(sum(k for _, k in rows) == sum(k for _, k in back), "fixed total")
    results = []
    for sort, expected in [(False, (0,1)), (True, (0,0))]:
        got = draw(rows, sort), draw(back, sort)
        require(got == expected, "draw")
        results.append(("sorted" if sort else "traversal", *got))
    try:
        check_units(rows, back[:-1])
    except ValueError as exc:
        require(str(exc) == "sample multiset changed", "wrong failure")
        results.append(("drop", "rejected", ""))
    else:
        raise ValueError("accepted lost unit")
    if "--mutate=drop" in sys.argv:
        check_units(rows, back[:-1])
    save("gate", "trial ascending descending", results)


def inventory():
    plans = {}
    for line in TRACE.splitlines():
        n, status, modules, explanation = line.split("|")
        require(int(n) not in plans, "duplicate")
        plans[int(n)] = (status, modules, explanation)
    skip = {int(line[:3]):line[4:] for line in SKIP.splitlines()}
    require(not plans.keys() & skip.keys(), "overlap")
    with (ROOT / "tasks.csv").open() as f:
        tasks = {int(r["id"][1:]):r for r in csv.DictReader(f) if r["id"][1:].isdigit()}
    found = {n for n in range(660,713) if re.search("line|paragraph",tasks[n]["title"],re.I)}
    require(found == plans.keys() | skip.keys(), found ^ (plans.keys() | skip.keys()))
    scope, sources = [], {}
    for n in range(660,713):
        r = tasks[n]
        status, modules, reason = plans.get(n, ("excluded","",skip.get(n,"title outside frame")))
        primary = ("ZL against GC" if n == 681 else "ZL") if n in plans else ""
        scope.append((n,r["title"],r["finding_ids"],int(n in found),primary,status,reason,modules))
        for name in modules.split():
            sources.setdefault(name, []).append(n)
    save("inventory","task title findings matched primary status rationale sources",scope)
    rows = []
    for name, owners in sorted(sources.items()):
        raw = (HERE/(name+".py")).read_bytes()
        tree = ast.parse(raw)
        # Line indexes are navigation aids for the manual data-flow review.
        def lines(test):
            return " ".join(map(str, sorted({node.lineno for node in ast.walk(tree) if test(node)})))
        sets = lines(lambda x: isinstance(x,(ast.Set,ast.SetComp)) or
                     isinstance(x,ast.Call) and getattr(x.func,"id",None) in {"set","frozenset"})
        draws = lines(lambda x: isinstance(x,ast.Call) and getattr(x.func,"attr",None) in
                      {"choice","choices","shuffle","sample","randrange","integers","permutation"})
        rows.append((name, " ".join(map(str,owners)), sha256(raw).hexdigest(),sets,draws))
    save("sources","module tasks sha256 set_lines draw_lines",rows)
    print(len(found),len(plans),len(sources))


if __name__ == "__main__":
    gate()
    inventory()
