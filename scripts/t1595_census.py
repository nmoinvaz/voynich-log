"""T1595: write the census from the hand-read classification below and the first-gap results.

Usage: t1595_census.py READERS.csv HISTORY.csv OUT.csv
Code line numbers are in scripts/ at 44fd9dc0.
"""
import csv
import sys

T328 = ("t328.lines",)
T434 = ("t434.vlines",)

# findings, task, script, IT2a arm, class, file and reader for IT2a, marks, readers checked, code lines, note
ROWS = [
    ("F337", "T328", "t328_gap_junction.py", "yes", "own", "dl or repo IT2a-n.txt; t328 lines", "<->", T328,
     "t328_gap_junction.py:12-28,89-90", "IT2a path is argv; output results/t328_it2a.md"),
    ("F361", "T339", "t338_339.py", "no", "none", "none (ZL3b-n.txt only)", "ZL <->", (),
     "t338_339.py:18-38,96", ""),
    ("F343", "T343", "t343_stem_columns.py", "yes", "own", "IT2a by argv; t328 lines", "<->", T328,
     "t343_stem_columns.py:8,21,64-65; t328_gap_junction.py:12-28", "margin pairs do not use gaps"),
    ("F350", "T348", "t348_vertical_avoid.py", "yes", "own", "IT2a by argv; t328 lines", "<->", T328,
     "t348_vertical_avoid.py:13,36-37,61-62; t328_gap_junction.py:12-28", ""),
    ("F353", "T357", "t357_null_audit.py", "yes", "own", "IT2a by argv; t328 lines", "<->", T328,
     "t357_null_audit.py:11,40-41,76-77; t328_gap_junction.py:12-28", ""),
    ("F382", "T374", "t374_end_knows.py", "yes", "own", "IT2a by argv; t328 lines", "<->", T328,
     "t374_end_knows.py:16,22-35,97-99", ""),
    ("F383 F391", "T375", "t375_final_forms.py", "yes", "own", "IT2a by argv; t328 lines", "<->", T328,
     "t375_final_forms.py:14-15,93-94", ""),
    ("F389", "T380", "t380_reset_without_forms.py", "yes", "own", "IT2a by argv; t328 lines", "<->", T328,
     "t380_reset_without_forms.py:11,46-47", "IT2a controls failed by the rule; values were computed"),
    ("F434", "T410", "t410_gap_split.py", "yes", "own", "repo IT2a-n.txt; t328 lines", "<->", T328,
     "t410_gap_split.py:18,29,59-61", ""),
    ("F454", "T389", "t389_panel.py", "no", "none", "none (ZL3b-n.txt only)", "ZL <->", (),
     "t389_panel.py:15,40,60-64,256-261", ""),
    ("F462", "T414", "t414_boot.py", "partial", "mixed",
     "items 4 6 8 9: t328 lines; items 1 2 3 5 7: t414_load.lines_any", "<-> for items 4 6 8 9; space for 1 2 3 5 7", T328,
     "t414_boot.py:41-51,80-92,185-188; t414_load.py:20-33; t414_bh.py:53-54",
     "lines_any replaces <-> with a period (t414_load.py:28) and returns no gap field"),
    ("F467", "T414", "t414_bh.py", "yes", "own", "repo IT2a-n.txt; t328 lines", "<->", T328,
     "t414_bh.py:53-54; t328_gap_junction.py:20-26", "item 8 stem part"),
    ("F478", "T422", "t422b_stem_squeeze.py", "no", "none", "none (ZL3b-n.txt only)", "ZL <->", (),
     "t422b_stem_squeeze.py:99", ""),
    ("F496 F498", "T434", "t434c_restart_after_stem.py; t434e_stem_asymmetry.py", "yes", "own",
     "repo IT2a-n.txt; t434_load.vlines", "<->", T434,
     "t434_load.py:17-38; t434c_restart_after_stem.py:48-60,156-157; t434e_stem_asymmetry.py:48-64,143-144", ""),
    ("F507", "T434", "t434o_q_after_stem.py", "yes", "own", "repo IT2a-n.txt; t434_load.vlines", "<->", T434,
     "t434_load.py:17-38; t434o_q_after_stem.py:94-95", "control-failed: IT2a controls ran; the manuscript was not scored"),
    ("F513 F514 F516 F518", "T439",
     "t439c_stem_neighbors.py; t439d_fit_before_stem.py; t439c3_curve_ban.py; t439c2_pre_stem_checks.py", "yes", "own",
     "repo IT2a-n.txt; t434_load.vlines", "<->", T434,
     "t434_load.py:17-38; t439c_stem_neighbors.py:176-177; t439d_fit_before_stem.py:71-72; "
     "t439c3_curve_ban.py:62-63; t439c2_pre_stem_checks.py:83-84", ""),
    ("F790", "T646", "t646_run.py; t646_score.py", "no", "none", "none (IT2a is never swapped in)",
     "ZL <->; on GC2a, gap loci from ZL or IT2a", (),
     "t646_run.py:117-132,135-144; t646_score.py:264; t442_load.py:21-26",
     "IT2a only helps pick which GC2a lines get a mark; its text and mark positions are not used"),
    ("F809", "T691", "t691_hands.py", "yes", "own", "dl IT2a-n.txt; t328 lines", "<->", T328,
     "t691_hands.py:23,31-37; t389_panel.py:256-261", ""),
    ("F818", "T729", "t729_marks.py", "no", "none", "IT2a read only for word counts at ZL gap lines", "ZL <->", (),
     "t729_marks.py:20-28,40", "no IT2a gap pairs; T729 stopped at step 1"),
    ("F822", "T732", "t732_transfer.py", "yes", "zl-positions", "dl IT2a-n.txt; token_words at ZL gap positions", "ZL <->", (),
     "t732_transfer.py:33-79,82-118,121-134", ""),
    ("F824", "T736", "t736_groups.py", "yes", "own", "dl IT2a-n.txt; t721_post.reading_rows via t328 lines", "<->", T328,
     "t736_groups.py:27,90-92; t721_post.py:140-145", ""),
    ("F828", "T738", "t738_gaps.py", "yes", "own", "dl IT2a-n.txt; t738 read and flags", "<->",
     ("t738.read+flags",), "t738_gaps.py:26,36-87,199-214", "also checked equal to t328 lines (t738_gaps.py:205-206)"),
    ("F829", "T739", "t739_gate.py", "partial", "mixed",
     "regate: T736 IT2a units via reading_groups and t328 lines; T732 IT2a units at ZL positions",
     "<-> for T736 units; ZL <-> for T732 units", T328,
     "t739_gate.py:165,174-190; t736_groups.py:90-92; t721_post.py:140-145",
     "post hoc part of T739; its opener subsets use no gaps"),
    ("F833", "T734", "t734_rows.py; t734_panel.py; t734_joined.py", "no", "none",
     "none for the gap quantity (IT2a used for T369 blocks only)", "ZL <->; on GC2a, gap loci from ZL or IT2a", (),
     "t734_rows.py:50-67; t734_panel.py:31; t734_joined.py:162-164", ""),
    ("F840", "T730", "t730_nosplit.py", "yes", "own", "dl IT2a-n.txt; t328 lines", "<->", T328,
     "t730_nosplit.py:17,26,100-103", ""),
    ("F855", "T757", "t757_rows.py", "no", "none", "none (ZL variants only)", "ZL <->", (),
     "t757_rows.py:26-41", ""),
    ("F871", "T779", "t779_lead.py", "yes", "own", "dl IT2a-n.txt; t328 lines and read_none", "<->",
     ("t328.lines", "t779.read_none"), "t779_lead.py:24,37,87-116,429-433", "read_none takes pages with no language"),
    ("F876", "T763", "t763_units.py; t763_report.py", "yes", "own", "repo IT2a-n.txt; t763 parse and standard", "<->",
     ("t763.parse+standard", "t763.parse+standard rare"), "t763_units.py:31-86,366-380; t763_report.py:153",
     "asserted equal to t328 lines (t763_units.py:375)"),
]


def read(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def main(readers_path, history_path, out):
    readers = {r["reader"]: r for r in read(readers_path)}
    task_of = {r["finding"]: r["task"] for r in read(history_path)}
    seen = [f for row in ROWS for f in row[0].split()]
    if sorted(seen) != sorted(task_of) or len(seen) != len(set(seen)):
        raise ValueError("findings differ from the flagged list")
    result = []
    for findings, task, script, arm, cls, source, marks, used, code, note in ROWS:
        checked = cls in ("own", "mixed")
        if checked != bool(used):
            raise ValueError(f"{findings}: reader list does not fit the class")
        check = "not applicable"
        if checked:
            check = "agree" if all(readers[u]["check"] == "agree" for u in used) else "differ"
        for finding in findings.split():
            if task_of[finding] != task:
                raise ValueError(f"{finding}: task differs")
            result.append((finding, task, script, arm, source, marks, check, code, cls, "; ".join(used), note))
    result.sort(key=lambda r: int(r[0][1:]))
    with open(out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["finding", "task", "script", "IT2a_arm", "file_and_reader", "marks_taken_as_gaps",
                         "first_gap_check", "code_lines", "class", "readers_checked", "note"])
        writer.writerows(result)
    for name in ("own", "mixed", "zl-positions", "none"):
        found = [r[0] for r in result if r[8] == name]
        print(name, len(found), " ".join(found))


if __name__ == "__main__":
    main(*sys.argv[1:])
