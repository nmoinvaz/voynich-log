"""T802: do the gap-flagged producers beyond T797's four read IT2a's own gap marks? Plan: results/t802/plan.md.

Usage: t802_audit.py REPO BIBLES SCRIPTS DL OUTDIR
Code audit. Reads no score. Records, per T793-flagged finding (minus F811, F814, F864, F870), the IT2a arm's loader, mark and gap
source (hand-entered from the code, cited file:line), then recomputes the first IT2a gap per line for the three loaders that read
IT2a's own marks and sets it against T793's literal alignment. Writes OUTDIR/items.csv, checks.json, zl_alone.csv.
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO, SCRIPTS, DL, OUT = Path(sys.argv[1]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
WORK = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
import t434_load as V2  # noqa: E402
from t328_gap_junction import lines as lines1  # noqa: E402
from t418c_short_line_end import full_lines, LOC  # noqa: E402

SKIP = {"F811", "F814", "F864", "F870"}
IT = DL / "ivtff" / "IT2a-n.txt"
SHOW = ("IT2a-n", "CD2a-n", "RF1b-e")

L1 = "t328_gap_junction.py:12-30 lines(path): '<->' -> GAP (:20), flag on the next word (:25-26)"
L1T = "own `<->` in the file given"
L2 = "t434_load.py:17-41 vlines(repo,'IT2a'): '<->' -> GAP (:26), gapb flag per token (:31)"
L3 = "t418c_short_line_end.py:33-56 full_lines(path): '<->' -> GAP (:41), sep 'gap' (:48)"
OWN = "IT2a's own `<->`"
ZLP = "ZL positions"
NONE = "no IT2a arm"


def R(f, task, prod, arm, source, cls, chain, evid, zl_alone, note=""):
    return dict(finding=f, task=task, producer=prod, it2a_arm=arm, gap_source=source, loader_class=cls, loader_chain=chain,
                evidence=evid, zl_alone=zl_alone, note=note)


ROWS = [
    R("F337", "T328", "t328_gap_junction.py", "yes", OWN, "L1", L1 + "; main reads src = argv[5] (t328_gap_junction.py:89-90)",
      "results/t328_it2a.md:1 (src IT2a-n.txt), results/t328_it2a.log", "no"),
    R("F343", "T343", "t343_stem_columns.py", "yes", OWN, "L1", "t343_stem_columns.py:65 lines(repo / src); first gap per line :21 (same indexing as T797's t343_stem_columns.pairs)",
      "results/t343_it2a.md:1 (465 post-gap pairs)", "no", "F343's verdict is control-failed on ZL; the IT2a reading is the exploratory arm"),
    R("F350", "T348", "t348_vertical_avoid.py", "yes", OWN, "L1", "t348_vertical_avoid.py:62 lines(repo / src)",
      "results/t348_IT2a-n.md:1", "no"),
    R("F353", "T357", "t357_null_audit.py", "yes", OWN, "L1", "t357_null_audit.py:77 lines(repo / src)",
      "results/t357_IT2a-n.md:1", "no"),
    R("F361", "T339", "t338_339.py", "no", "ZL3b only", "-", "t338_339.py:21 opens voynich_20261028/data/ZL3b-n.txt (flagged_rows); t338_339.py:96 T.zl_lines(repo) is ZL's; no src argument, no IT2a",
      "grep IT2a t338_339.py = 0 hits; results/t338_339.md titled 'B hapax insertion candidates (ZL)'", "yes"),
    R("F382", "T374", "t374_end_knows.py", "yes", OWN, "L1", "t374_end_knows.py:99 lines(repo / src)",
      "results/t374/t374_IT2a-n.md:1; F382 text 'z 7.9 IT2a'", "no"),
    R("F383", "T375", "t375_final_forms.py", "yes", OWN, "L1", "t375_final_forms.py:94 lines(repo / src)",
      "results/t375/t375_IT2a-n.md:1", "no"),
    R("F389", "T380", "t380_reset_without_forms.py", "yes", OWN, "L1", "t380_reset_without_forms.py:47 J.lines(repo / src)",
      "results/t380/t380_IT2a-n.md:1", "no"),
    R("F391", "T375", "t375_final_forms.py", "yes", OWN, "L1", "t375_final_forms.py:94 lines(repo / src)",
      "results/t375/t375_IT2a-n.corrected.md:1; F391 text 'IT2a +.152, z 34'", "no"),
    R("F434", "T410", "t410_gap_split.py", "yes", OWN, "L1", "t410_gap_split.py:59-60 lines(repo / voynich_20261028/data/IT2a-n.txt) for k='IT'",
      "results/t410/t410.md rows 'Voynich IT A+B' (769 gap pairs)", "no"),
    R("F454", "T389", "t389_panel.py (+t389_explore.py)", "no", "ZL3b only", "-",
      "t389_panel.py:40 ZL = ZL3b-n.txt; :62-64 zl_lines(repo), J.lines(repo / ZL); no IT2a string anywhere in t389_panel.py or t389_explore.py (explore.py:11 uses P.voynich())",
      "results/t389/verdicts.md compares 14 texts poured into ZL's lines; grep IT2a t389_*.py = 0", "yes"),
    R("F462", "T414", "t414_load.py, t414_p12.py, t414_p1b.py, t414_boot.py", "yes (mixed)",
      "own `<->` for items 2, 4, 6, 8; gaps discarded for items 1, 3, 5, 7", "L1 (boot) / -",
      "items 1, 5, 7: TL.use('IT2a') (t414_p12.py:128, t414_p1b.py:49) swaps in t414_load.lines_any, which turns '<->' into '.' (t414_load.py:28,52), so no gap is read. "
      "Items 2, 4, 6, 8: t414_boot.py:47-49 L_by_quire reads G.lines(TL.path(repo,'IT2a')) = " + L1,
      "results/t414/part1_it2a.md; results/t414/SUMMARY.md rows 1, 5, 7 (IT2a) and 2 (IT2a quire intervals)", "no",
      "F462's own claim lists items 1, 2, 5, 7. Items 1, 5, 7 never use a gap; item 2 reads in-line junctions (own marks)"),
    R("F467", "T414", "t414_bh.py", "yes", OWN, "L1", "t414_bh.py:53-54 for var in ('ZL','IT2a'): lines(TL.path(repo, var)); TL.path = t414_load.py:17 -> IT2a-n.txt",
      "results/t414/part4_bh.md; results/t414/bh.json", "no"),
    R("F478", "T422", "t422b_stem_squeeze.py", "no", "ZL3b only", "-",
      "t422b_stem_squeeze.py:99 full_lines(.../ZL3b-n.txt); docstring :9 'Data: ZL only' is borne out by the call; records(ZL) :99",
      "results/t422b/t422b.md; the sibling t422a, c, d, f do open IT2a (t422a:185, t422c:49, t422d:119, t422f:87) but are not F478's producer", "yes",
      "F478's two flagged samples (margin 477, stem-space 578) come from this ZL-only script; IT2a has no uncertain spaces to mark"),
    R("F496", "T434", "t434c_restart_after_stem.py", "yes", OWN, "L2", L2 + "; t434c_restart_after_stem.py:157 T.vlines(repo, v) for v in ('ZL','IT2a')",
      "results/t434/t434c.md (R .641 IT2a)", "no"),
    R("F498", "T434", "t434e_stem_asymmetry.py", "yes", OWN, "L2", L2 + "; t434e_stem_asymmetry.py:144 T.vlines(repo, v)",
      "results/t434/t434e.md (Delta +.370 IT2a)", "no"),
    R("F507", "T434", "t434o_q_after_stem.py", "yes", OWN, "L2", L2 + "; t434o_q_after_stem.py:95 T.vlines(repo, v)",
      "results/t434/t434o_controls.md (IT2a control failed twice)", "no", "control failed on IT2a, so the finding is control-failed, not scored"),
    R("F513", "T439", "t439c_stem_neighbors.py", "yes", OWN, "L2", L2 + "; t439c_stem_neighbors.py:177 T.vlines(repo, v)",
      "results/t439/t439c.md (R_NB .160 IT2a)", "no"),
    R("F514", "T439", "t439d_fit_before_stem.py", "yes", OWN, "L2", L2 + "; t439d_fit_before_stem.py:72 T.vlines(repo, v)",
      "results/t439/t439d.md (F .111 IT2a)", "no"),
    R("F516", "T439", "t439c3_curve_ban.py", "yes", OWN, "L2", L2 + "; t439c3_curve_ban.py:63 T.vlines(repo, v) -> N.tokens",
      "results/t439/t439c3.md", "no"),
    R("F518", "T439", "t439c2_pre_stem_checks.py, t439c4_length_check.py", "yes", OWN, "L2",
      L2 + "; t439c2_pre_stem_checks.py:84 and t439c4_length_check.py:58 T.vlines(repo, v)", "results/t439/t439c2.md", "no"),
    R("F790", "T646", "t646_run.py, t646_explore.py", "no", "ZL3b (GC arm: line flags at ZL-or-IT2a gap loci)", "-",
      "t646_run.py:6 'IT2a is never swapped'; :173 files[inside] = GC file or ZL3b; GC arm's flags come from t442_load.py:21-26 gap_loci = union of ZL3b and IT2a loci, set after the line's last word, 'splits nothing' (t646_run.py:8-9, :117-130). "
      "t646_explore.py reads IT2a only for items 7b, 1b (gap replaced by '.', t646_explore.py:38)",
      "results/t646/README.md:70 'GC marks no drawing gaps, so the plant-stem parts of items 4 and 8 stay untested outside ZL and IT2a'", "yes",
      "The IT2a rows in the T646 table come from T414, T636 and T635, not from a T646 IT2a run"),
    R("F809", "T691", "t691_hands.py", "yes", OWN, "L1", "t691_hands.py:33-37 path = dl/ivtff/{name}-n.txt; self.L = J.lines(self.path); READINGS ZL3b, IT2a (:23)",
      "results/t691/t691.md (IT2a 19-20/20 gates)", "no"),
    R("F818", "T729", "t729_marks.py", "no", "ZL3b loci; IT2a read at them", "-",
      "t729_marks.py:28 gap = {k for k,t in zl.items() if '<->' in t}; IT2a enters only at :40 di = word-count difference at ZL's gap loci",
      "results/t729/notes.md; F818 text '616 ZL gap loci'", "yes", "blocked finding: GC2a has no gap marks, so it asks of GC2a where ZL marked gaps"),
    R("F822", "T732", "t732_transfer.py (t732_rows.py)", "yes (at ZL's positions)", ZLP, "-",
      "t732_transfer.py:4 'the gap positions are ZL's'; :129-131 pairs = T.rows_of(lines(ZL3b-n.txt)); :129 token_words(IT2a-n.txt) read at ZL's (line, word) indexes; :140-153 mapped() keeps a pair if token counts match",
      "results/t732/notes.md; F822 text 'IT2a ... M3'", "yes"),
    R("F824", "T736", "t736_groups.py", "yes", OWN, "L1", "t736_groups.py:91 T.reading_rows(dl, name); t721_post.py:140-141 lines(dl/ivtff/{name}-n.txt) = " + L1,
      "results/t736/notes.md; gate_IT2a.json", "no", "same chain as T721 (F811), which T797 found on own marks"),
    R("F828", "T738", "t738_gaps.py", "yes", OWN, "L1", "t738_gaps.py:199-206 load(): path = dl/ivtff/{name}-n.txt for READINGS ZL3b, IT2a; own read(path) :55-72 checked equal to t328 lines :205-206",
      "results/t738/README.md", "no"),
    R("F829", "T739", "t739_gate.py", "partly", "ZL3b opener rows; beside units reuse T736's IT2a groups", "-",
      "t739_gate.py:119-121 load_margin = T.rows_of(lines(ZL3b-n.txt))[2] (line openers; no IT2a); IT2a appears only in run_regate :183-188 via t736_groups.reading_groups (own marks, as F824)",
      "results/t739/t739.md; plan.md:7-8", "yes",
      "the sweep that supports F829 uses ZL3b's openers; the T793 flag is 'control' on the 452 pairs"),
    R("F833", "T734", "t734_joined.py, t734_rows.py", "no", "ZL3b (GC replaces ZL)", "-",
      "t734_rows.py:15-27 joined_file edits a GC file; t646_run.py's jobs run with GC in ZL's place; t734_joined.py:162 names = ZL, IT2a, GC2a are the item-7 samples (word-level, gaps read as '.')",
      "results/t734/README.md:37 'In these runs GC replaces the file the scripts call ZL'", "yes"),
    R("F840", "T730", "t730_nosplit.py", "yes", OWN, "L1", "t730_nosplit.py:101 load(): lines(dl/ivtff/{name}-n.txt) for READINGS ZL3b, IT2a (:26)",
      "results/t730/t730.md (44 restarts in IT2a)", "no"),
    R("F855", "T757", "t757_*.py", "no", "ZL3b variants", "-",
      "t757_edits.py:1 'Generate and audit local ZL variants'; t757_rows.py:1 runs T734's jobs on one frozen ZL variant; grep IT2a in t757_* = 1 hit (t757_split.py:28, a string split of T434g's posted result)",
      "results/t757/README.md table 'ZL input'", "yes"),
    R("F871", "T779", "t779_lead.py", "yes", OWN, "L1", "t779_lead.py:88 read() = lines(dl/ivtff/{name}-n.txt); READINGS ZL3b, IT2a (:37); pool flag 'not next to a gap' uses that reading's own flags",
      "results/t779/README.md rows 'IT2a restart 190'", "no"),
    R("F876", "T763", "t763_units.py, t763_report.py", "yes", OWN, "L1", "t763_units.py:369-375 for name in ZL3b, IT2a: legacy.lines(path) checked equal to its plain and numeric readers",
      "results/t763/README.md 'IT2a has no changes under this numeric-code rule'", "no"),
]


def loci_line(path):
    out, lang = [], {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        if any(re.fullmatch(r"[a-z]+", x) for x in t.split(".")) and lang.get(m[1]):
            out.append(f"{m[1]}.{m[2]}")
    return out


def loci_full(path):
    out, lang = [], {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = LOC.match(raw)
        if not m or not lang.get(m[1]):
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        if any(x and x not in ".," and x != "GAP" for x in re.split(r"([.,])", t)):
            out.append(f"{m[1]}.{m[2]}")
    return out


def compare(first, t793, subset=None):
    keys = [k for k in first if subset is None or k in subset]
    same = [k for k in keys if first[k] == t793.get(k)]
    off = [k for k in keys if first[k] is not None and k in t793 and first[k] != t793[k]]
    mine_only = [k for k in keys if first[k] is not None and k not in t793]
    al_only = [k for k in keys if first[k] is None and k in t793]
    return dict(lines=len(keys), first_gap_lines=sum(first[k] is not None for k in keys), agree=len(same), differ=len(off),
                loader_only=len(mine_only), alignment_only=len(al_only), differ_loci=sorted(off)[:30],
                differ_by=sorted({first[k] - t793[k] for k in off}))


def main():
    t793 = defaultdict(list)
    for r in csv.DictReader(open(WORK / "results/t793/alignment.csv")):
        if r["edition"] == "IT2a-n" and r["scope"] == "literal" and r["status"] != "lost" and r["word"] and int(r["word"]) >= 1:
            t793[r["locus"]].append(int(r["word"]))
    t793 = {k: min(v) for k, v in t793.items()}

    out = {}
    L = lines1(IT)
    names = loci_line(IT)
    assert len(L) == len(names)
    f1 = {n: next((k for k, g in enumerate(r[3]) if g), None) for n, r in zip(names, L)}
    out["L1_t328_lines"] = compare(f1, t793)

    V = V2.vlines(REPO, "IT2a")
    f2 = {}
    clean01 = set()
    for v in V:
        k = f"{v['page']}.{v['num']}"
        f2[k] = next((j for j, g in enumerate(v["gapb"]) if g), None)
        if v["clean"] and v["ltype"] in ("P0", "P1"):
            clean01.add(k)
    out["L2_t434_vlines_all"] = compare(f2, t793)
    out["L2_t434_vlines_clean_P0_P1"] = compare(f2, t793, clean01)
    out["L2_unclean_lines_with_gap"] = sum(1 for v in V if v["gap"] and not v["clean"])

    FL = full_lines(IT)
    nm3 = loci_full(IT)
    assert len(FL) == len(nm3), (len(FL), len(nm3))
    f3 = {n: next((j for j, t in enumerate(l["toks"]) if t[0] == "gap"), None) for n, l in zip(nm3, FL)}
    out["L3_t418c_full_lines"] = compare(f3, t793)

    out["alignment_lines"] = len(t793)
    out["alignment_outside_L1_lines"] = len([k for k in t793 if k not in f1])
    out["alignment_outside_L2_lines"] = len([k for k in t793 if k not in f2])

    flagged = defaultdict(list)
    for r in csv.DictReader(open(WORK / "results/t793/flagged.csv")):
        flagged[r["finding"]].append(r)
    fl_all = sorted(flagged)
    assert len(fl_all) == 37
    want = [f for f in fl_all if f not in SKIP]
    assert [r["finding"] for r in ROWS] == want, set(want) ^ {r["finding"] for r in ROWS}

    rows = []
    for r in ROWS:
        fr = flagged[r["finding"]]
        best = {}
        for x in fr:
            if x["edition"] in SHOW:
                k = (x["edition"], x["sample"], x["role"])
                best[k] = (int(x["changed"]), int(x["original"]))
        r["t793_samples"] = "; ".join(f"{e} {s}/{ro} {c}/{o}" for (e, s, ro), (c, o) in sorted(best.items()))
        top = max((x for x in fr if x["edition"] == "IT2a-n"), key=lambda x: int(x["original"]), default=None)
        r["t793_IT2a_changed"] = f"{top['changed']}/{top['original']}" if top else ""
        r["t793_IT2a_sample"] = top["sample"] if top else ""
        r["t793_role"] = "+".join(sorted({x["role"] for x in fr}))
        rows.append(r)
    cols = ["finding", "task", "producer", "t793_role", "it2a_arm", "gap_source", "loader_class", "loader_chain", "evidence", "zl_alone",
            "t793_IT2a_sample", "t793_IT2a_changed", "t793_samples", "note"]
    with open(OUT / "items.csv", "w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    z = [r for r in rows if r["zl_alone"] == "yes"]
    with open(OUT / "zl_alone.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["finding", "task", "reason", "T793 IT2a changed (sample)", "T793 all editions (changed/original)"])
        for r in z:
            w.writerow([r["finding"], r["task"], r["gap_source"], f"{r['t793_IT2a_changed']} ({r['t793_IT2a_sample']})", r["t793_samples"]])
    out["findings_audited"] = len(rows)
    out["zl_alone"] = [r["finding"] for r in z]
    out["by_arm"] = {k: [r["finding"] for r in rows if r["it2a_arm"].startswith(k)] for k in ("yes", "no", "partly")}
    (OUT / "checks.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


main()
