"""Map T809 physical units to script sites and findings. Read sources as data."""
import csv
from collections import defaultdict
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t763_index as idx
from t809_audit import write
from t809_slots import require


# IDs identify finding inputs, never generated controls. Parent rows stop before further filtering.
def catalog():
    jobs = []

    def add(f, producer, kinds="pair", scopes="A B", parser="plain", selection="all", role="input", both=False):
        for scope in scopes.split():
            for kind in kinds.split():
                for name in ("ZL3b", "IT2a"):
                    status = role if both or name == "ZL3b" else "other reading"
                    jobs.append((f"F{f:03}" if f else "", producer, status, name, parser, scope, selection, kind))

    def earlier(f, producer, kinds="pair", role="input"):
        add(f, producer, kinds, parser="braceless", role=role)

    earlier(43, "t043_tallies")
    earlier(49, "t045_separators", "pair break-page")
    earlier(50, "t056_edge_lines", "pair break-page")
    earlier(54, "t061_repeat_sources", "pair break-page")
    earlier(56, "t063_two_processes", "pair break-page", "parent")
    earlier(62, "t066_stream")
    earlier(67, "t072_uncertain", "literal-clear literal-doubtful", "parent")
    earlier(71, "t060_edge_pos", "pos-first pos-2 pos-3 pos-4 pos-5 pos-6 pos-last")
    earlier(76, "t079_len_rhythm")
    earlier(77, "t080_len_local", "pair far2")
    earlier(95, "t095_100_battery", "pair break-page")
    add(119, "t117_122", "pair break-page break-trim", "B", "braceless")
    earlier(125, "t127_129_092", "break-longpage")
    add(190, "t184_192", "pair break-page")
    add(178, "t170_176", scopes="A1 B2 B3", role="parent")
    add(212, "t214_chol", "triple four", "AB", role="parent")
    add(214, "t216_junction", "long-right break-start", role="parent")
    for f in (215, 216, 218):
        add(f, "t215_217_218", role="parent")
    for f, mod in [(217, "t219_core"), (223, "t225_grid"), (236, "t238_reverse"),
                   (237, "t239_chain"), (300, "t298_indicator3")]:
        add(f, mod, role="parent")
    for f, mod in [(323, "t325_oddity_screen"), (325, "t327_oddity_screen2")]:
        add(f, mod, "pair break-start")
    for f, mod in [(331, "nulls_screen"), (332, "nulls_screen"), (333, "nulls_affix"),
                   (334, "nulls_class"), (335, "nulls_hapax_explore")]:
        add(f, mod, "pair triple", role="parent")
    add(337, "t328_gap_junction", "gap", "AB A B", both=True)
    for f, mod in [(337, "t328_gap_junction"), (389, "t380_reset_without_forms"), (454, "t389_panel")]:
        add(f, mod, "space", "AB", selection="gap-pages", both=f != 454)
        if f != 389:
            add(f, mod, "break-para", "AB", selection="gap-pages", both=f != 454)
        if f != 337:
            add(f, mod, "space", "AB", selection="break-para-pages", both=f != 454)
    for kind in ("gap-unmarked", "break-unmarked"):
        add(389, "t380_reset_without_forms", "space-unmarked", "AB", selection=kind+"-pages", both=True)
    add(370, "t362_square")
    add(375, "t367_word_profile")
    for f in (376, 377):
        add(f, "t368_agreement", "pair far1")
    add(387, "t378_allographs", "space", "AB", role="parent", both=True)
    add(389, "t380_reset_without_forms", "break-para gap gap-unmarked break-unmarked", "AB", both=True)
    add(396, "t384_memorized", "space-long", both=True)
    add(398, "t383_context", "space", "AB", role="parent", both=True)
    add(401, "t383_fingerprint", "space", "AB", role="parent", both=True)
    add(405, "t385_c_codenames", "triple one-off", "B", both=True)
    add(405, "t385_cp_codenames", "one-off rare-word", "B", both=True)
    add(405, "t385_cx_explore", "one-off rare-word", "B", selection="later", both=True)
    add(414, "t386_abab", "four break-four", "AB", both=True)
    add(419, "t396_slot_carry", role="parent")
    add(428, "t404_split_words", "break-para", "AB", both=True)
    add(430, "t406_fragments", "space", "AB", both=True)
    add(434, "t410_gap_split", "space gap", both=True)
    add(438, "t413b_last_word_junction", "junction-mid junction-last junction-plast", both=True)
    add(454, "t389_panel", "pair")
    add(454, "t389_panel", "gap break-para", "AB")
    for f, mod, kinds in [(458, "t419b_paradigms", "pair"), (462, "t414_p12", "pair"),
                          (463, "t414_p12", "pair"), (465, "t367_word_profile", "pair"),
                          (466, "t414_p12", "pair"),
                          (513, "t439c_stem_neighbors", "space"),
                          (518, "t439c2_pre_stem_checks", "space")]:
        add(f, mod, kinds, role="parent", both=True)
    for f, mod in [(485, "t430_stroke_junction"), (492, "t437_entry_side"), (511, "t439a_entry_given_rest")]:
        add(f, mod, "stroke", "AB", both=True)
    add(494, "t434a_lookahead", "break-clean", "all-P A B", "layout", both=True)
    add(500, "t434g_split_words", "break-clean2", "all-P A B", "layout", both=True)
    add(500, "t434g_split_words", "clean-mid", "all-P", "layout", both=True)
    add(551, "t468_spellbook", role="parent")
    add(557, "t454_tironian", "top30")
    add(613, "t541_voynich_pairs", role="parent")
    add(667, "t594_dropped_spaces", "pair common", role="parent")
    add(669, "t596_cut_coupling", "common", role="parent")
    add(680, "t584_hands_coupling", scopes="A1 B2 B3 B5", role="parent")
    add(689, "t619_plume", "plume-all plume-lang plume-q plume-page", "AB", selection="matched", both=True)
    add(695, "t622_pages", "one-off rare-word", "B", selection="later", role="parent", both=True)
    add(712, "t614_practice_perm", scopes="A1", role="parent")
    add(783, "t702_rho", "no-open", "AB", both=True)
    for f, mod in [(799, "t690_hands"), (831, "t719_halves"), (873, "t718_common")]:
        add(f, mod, "pair", "A B A1 A-1 B2 B3 B5", both=True)
    groups = "AB hand1 hand2 hand3 hand4 hand5 A-1"
    add(809, "t691_hands", "gap break-para", groups, both=True)
    add(809, "t691_hands", "space", groups, selection="break-para-pages", both=True)
    add(809, "t691_hands", "space break-para", groups, selection="gap-pages", both=True)
    for mode in ("plain", "join"):
        add(850, "t754_join", parser=mode)
    for mod in ("t777_junction", "t777_premise"):
        add(869, mod, "marked-first marked-later", "AB A B", "written", both=True)
    add(884, "t790_phrase", "pair triple", "A B AB", selection="phrase", both=True)
    add(893, "t799_quire", "triple", "B", selection="phrase", both=True)
    add(0, "T806 rule", "touch", "A B", role="rule only", both=True)
    return sorted(jobs)


def loaders():
    for seed in idx.ROOTS + ["t621_forms.read", "t762_rerun.loader", "t790_phrase.load",
                             "t442_ivtff.read", "t434_load.toks", "t072_uncertain.inline"]:
        mode = "plain"
        if seed.split(".")[0] in ("repeat_screen", "t086_087_line_shape", "t127_129_092",
                                   "t144_b_piano", "chant_match", "t072_uncertain"):
            mode = "braceless"
        elif seed.startswith(("t294_", "t322_")):
            mode = "fused-gap"
        elif seed.startswith(("t442_", "t434_load.toks")):
            mode = "written"
        elif seed == "t409_label_closers.words":
            mode = "long"
        elif seed == "t434_load.vlines":
            mode = "layout"
        elif seed.startswith("t621_"):
            mode = "rare"
        if seed.startswith("t762_"):
            modes = ("plain", "rare", "written")
        elif seed.startswith("t414_"):
            modes = ("plain", "join")
        elif seed in ("vx.lines", "t130_133.zl_lines"):
            modes = ("plain", "braceless")
        else:
            modes = (mode,)
        for mode in modes:
            yield seed, mode


# Inventory candidates conservatively. Reaching an adjacency helper does not prove that a
# finding ran it, so keep this static evidence separate from confirmed unit selections.
SITES = re.compile(
    r"zip\(\s*(\w+),\s*\1\[1:|\bpairwise\(|"
    r"\b(?:words|word|ws|l|ln|line|w|ww|row|stream|tokens|p|pg|s)\[\w+\s*[+-]\s*1\]|"
    r"range\(len\((?:words|ws|line|ln|l|w|pg)\)\s*-\s*[12]\)|"
    r"\[\w+:\w+\s*\+\s*[23]\]")


# Parent windows used by shared functions. An import or function call cannot identify
# which sample, if any, contributed to a reported value.
HELPERS = {
    "mx.retention": "pair break-page", "mx.coupling": "pair break-page",
    "scorecard.edge": "pair break-page", "scorecard.reset": "pair break-start",
    "scorecard.word_mi": "pair", "t045_separators.coupling": "pair break-page",
    "t056_edge_lines.split_pairs": "pair break-page",
    "t215_217_218.pairs_in_lines": "pair",
    "t325_oddity_screen.pairings": "pair break-start",
    "t327_oddity_screen2.pairings": "pair break-start",
    "t328_gap_junction.pairs": "space gap break-para",
    "t367_word_profile.profile": "pair",
    "t389_panel.item2": "pair", "t389_panel.item4": "space gap break-para",
    "t414_p12.pairs_pg": "pair", "t414_p12.profile_page": "pair",
    "t439a_entry_given_rest.vpairs": "stroke",
}


def inventory(out, jobs, data):
    sources = {p.stem: p.read_text() for p in sorted(HERE.rglob("*.py"))
               if not p.name.startswith("t809_")}
    prev = {r["script"][:-3]: r for r in idx.read("results/t763/scripts.csv")}
    prefix = {r["script"][:-3]: r for r in idx.read("results/t792/scripts.csv")}
    reached, _, literals, _ = idx.index(sources, [s for s, _ in loaders()] + list(HELPERS))
    readers = {m: refs - HELPERS.keys() for m, refs in reached.items()}
    sites = {m: [str(i) for i, line in enumerate(s.splitlines(), 1) if SITES.search(line)]
             for m, s in sources.items()}
    prior = {r["id"]: r["script_candidates"].split() for r in idx.read("results/t763/finding_audit.csv")}
    era = {r["id"]: r["reaching_scripts"].split() for r in idx.read("results/t792/prefix_findings.csv")}
    manual = defaultdict(set)
    for fid, mod, *_ in jobs:
        manual[fid].add(mod)
        require(mod in sources or not fid, "unknown script " + mod)
    tasks = {r["id"]: r for r in idx.read("tasks.csv")}
    findings = idx.read("findings.csv")
    attached, ledger, pools = defaultdict(set), [], []
    for row in findings:
        fid, tid = row["id"], row["task_id"]
        names = idx.producers(sources, tasks.get(tid, {"id": tid, "script": ""}), row["result_file"])
        names.update(prior.get(fid, []))
        names.update(era.get(fid, []))
        names.update(manual[fid])
        for m in names:
            attached[m].add(fid)
        helpers = set()
        for m in sorted(names):
            roots = readers.get(m, set())
            hits = sorted(reached.get(m, set()) & HELPERS.keys())
            if not hits or not roots or m in manual[fid]:
                continue
            helpers.add(m)
            kinds = sorted({k for h in hits for k in HELPERS[h].split()})
            parser = "braceless" if int(fid[1:]) < 152 else "plain"
            for reading in ("ZL3b", "IT2a"):
                for kind in kinds:
                    key = (reading, parser, "AB", "all", kind)
                    if key not in data:
                        continue
                    row = data[key]
                    pools.append([fid, tid, m, " ".join(hits), *list(row.values())[:-1]])
        status = ("mapped" if manual[fid] else "helper candidate" if helpers else
                  "static candidate" if any(sites.get(m) for m in names) else "no direct site assigned")
        ledger.append([fid, tid, status, " ".join(sorted(manual[fid])), " ".join(sorted(names))])
    write(out/"inventory.csv", "finding task status measured_scripts candidate_scripts".split(), ledger)
    write(out/"helper_screens.csv", ["finding", "task", "candidate", "helpers",
                                     *list(next(iter(data.values())))[:-1]], pools)
    records = []
    for m in sorted(set(sources) | set(prev) | set(prefix)):
        roots = readers.get(m, set()) | set(prev.get(m, {}).get("readers", "").split())
        if m in prefix:
            roots.add(prefix[m]["seed"])
        records.append([m, int(m in prev), int(m in prefix), " ".join(sorted(roots)),
                        " ".join(sites.get(m, [])), " ".join(map(str, literals.get(m, []))),
                        " ".join(sorted(attached[m]))])
    write(out/"scripts.csv", "script map763 map792 readers candidate_lines literal_lines findings".split(), records)
    return {row["id"]: row["task_id"] for row in findings}, records


def main(out):
    jobs = catalog()
    with (out/"units.csv").open() as f:
        rows = list(csv.DictReader(f))
    data = {tuple(list(row.values())[:5]): row for row in rows}
    names, scripts = inventory(out, jobs, data)
    header = list(rows[0])[:-1]
    output, flags = [], []
    for fid, mod, status, *key in jobs:
        r = data[tuple(key)]
        line = [fid, names[fid] if fid else "T806", mod, status, *[r[k] for k in header]]
        output.append(line)
        if r["above5"] not in ("", "unscored"):
            flags.append(line)
    columns = ["finding", "task", "producer", "role", *header]
    write(out/"producer_counts.csv", columns, output)
    write(out/"flagged.csv", columns, flags)
    base = []
    for seed, mode in loaders():
        for row in rows:
            selection = "phrase" if seed == "t790_phrase.load" else "all"
            if row["selection"] != selection or row["parser"] != mode or row["scope"] not in ("AB", "A", "B", "all-P"):
                continue
            kinds = ("literal-clear", "literal-doubtful") if seed.startswith("t072") else (
                "pair", "space", "gap", "break-page", "break-para")
            if seed == "t790_phrase.load":
                kinds = ("pair", "triple")
            if row["unit"] in kinds:
                base.append([seed, *[row[k] for k in header]])
    write(out/"loader_screens.csv", ["loader", *header], base)
    write(out/"loader_flags.csv", ["loader", *header],
          [r for r in base if r[-1] not in ("", "unscored")])
    print(len(names), "findings,", len(scripts), "sources,", len(output), "mapped rows,", len(flags), "flags")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
