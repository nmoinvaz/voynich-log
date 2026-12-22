"""T483: build corrections.csv from the live ledger.

Every edit is listed here by hand. Old values are read from the ledger, so rerun this if a listed cell has changed.
Every new path must exist on main or in this branch, and every quoted file line is looked up, not typed.
Usage: t483_corrections.py LEDGER_DIR OUT.csv [COMMIT]"""
import collections, csv, fnmatch, re, subprocess, sys
from pathlib import Path

LEDGER, OUT = Path(sys.argv[1]), Path(sys.argv[2]); ROOT = Path(__file__).resolve().parent.parent
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, check=True).stdout
MAIN = sys.argv[3] if len(sys.argv) > 3 else "main"
ON_MAIN = set(git("ls-tree", "-r", "--name-only", MAIN).split("\n"))
HERE = {str(p.relative_to(ROOT)) for p in (ROOT / "results/t483").rglob("*") if p.is_file()} | {str(p.relative_to(ROOT)) for p in (ROOT / "scripts").glob("t483*.py")}
read = lambda n: {r["id"]: r for r in csv.DictReader(open(LEDGER / n, newline="", encoding="utf-8"))}
T, F = read("tasks.csv"), read("findings.csv"); ROWS, KIND = [], collections.Counter(); SEEN = {}


def text(path): return (ROOT / path).read_text(encoding="utf-8") if path in HERE else git("show", f"{MAIN}:{path}")


def at(path, pattern):
    """path:line of the first line matching pattern."""
    for i, l in enumerate(text(path).split("\n"), 1):
        if re.search(pattern, l): return f"{path}:{i}"
    sys.exit(f"{path}: no line matches {pattern!r}")


def edit(kind, rid, col, new, evidence):
    table, name = (T, "tasks.csv") if rid[0] == "T" else (F, "findings.csv")
    old = table[rid][col]; assert new != old, (rid, col); assert (rid, col) not in SEEN, (rid, col); SEEN[rid, col] = 1
    if col == "result_file" or col == "script":
        for p in re.findall(r"(?:scripts|results|early)/[\w./*-]+", new):
            assert p in ON_MAIN | HERE or any(fnmatch.fnmatch(f, p) for f in ON_MAIN), (rid, p)
    ROWS.append(dict(file=name, id=rid, column=col, old=old, new=new, evidence=evidence)); KIND[kind] += 1


def note(kind, rid, extra, evidence, col="caveats"):
    old = (T if rid[0] == "T" else F)[rid][col]
    edit(kind, rid, col, f"{old}; {extra}" if old.strip() else extra, evidence)


# 1. Empty result files, F001-F041
S, R, C = "scripts/", "results/t483/rerun/", "results/t483/recovered/"
for rid, path, pattern in [
    ("F001", S + "repeat_screen_result.md", r"540 language x scheme pairs"), ("F002", R + "t002_rounds.md", r"\| 1 \| lat \| 6"),
    ("F003", S + "datatypes_screen_result.md", r"neume .*2\.57 \| 2\.15 \| 1\.47"), ("F004", S + "scale_direction_result.md", r"i>a 0/a>i 4365"),
    ("F005", S + "scale_test_result.md", r"\+21\.7%"), ("F006", S + "codebook_fit2_result.md", r"Control failed: undecided"),
    ("F007", S + "period_test_result.md", r"Voynich B .*\+0\.02 \[-0\.08, \+0\.14\]"), ("F008", S + "magic_test_result.md", r"0\.77 .*5\.80"),
    ("F009", S + "tablature_test_result.md", r"control\).*0\.91"), ("F010", S + "absence_test_result.md", r"marked share 90%"),
    ("F011", S + "normalize_test_result.md", r"balance 0\.88"), ("F012", S + "syllable_test_result.md", r"0\.28 \| 0\.59 \| 1\.05"),
    ("F013", R + "t013.md", r"73%"), ("F014", C + "f014.txt", r"6\.2 semitones"), ("F015", C + "f015.txt", r"58% \| 42%"),
    ("F016", R + "sukhotin.md", r"o a y"), ("F017", S + "modifier_test_result.md", r"accuracy 98%"), ("F018", C + "f018.txt", r"f75r_roles"),
    ("F019", S + "glyph_dist.json", r"21944"), ("F020", R + "frame_strip.md", r"0\.13"), ("F021", R + "neume_test.md", r"84%"),
    ("F022", C + "f022.txt", r"B_neume_entry"), ("F023", R + "t023.md", r"939"), ("F024", R + "chord_order.md", r"83%"),
    ("F025", C + "f025_f026.txt", r"27 of 88"), ("F026", C + "f025_f026.txt", r"Macer.*0\.23"), ("F027", C + "f027.txt", r"8\.0 .*5%"),
    ("F028", S + "chant_match_result.md", r"6\.05%"), ("F029", C + "f029.txt", r"best score -1\.424"), ("F030", C + "f030.txt", r"sung\.wav"),
    ("F031", C + "f031.txt", r"53 lines"), ("F032", S + "slot_types_result.md", r"Vietnamese.*4/6"), ("F033", S + "chant_lib_result.md", r"70\.1%"),
    ("F034", C + "f034.txt", r"decoded \(32 notes\)"), ("F035", R + "two_hymns.md", r"32\.1%"), ("F036", R + "survivor.md", r"1\.8%"),
    ("F037", R + "cycles.md", r"49%"), ("F038", C + "f038.txt", r"11%"), ("F039", R + "water_test.md", r"0\.023"),
    ("F040", S + "numeral_tables_result.md", r"6\.74"), ("F041", R + "t041.md", r"2/8")]:
    new = path + (", scripts/chant_lib_surrogate.md" if rid == "F033" else ", results/t483/rerun/t002_stage1.md" if rid == "F002" else "")
    edit("empty result file, F001-F041", rid, "result_file", new, at(path, pattern))
note("F001 has no pointer to F544", "F001", "Correction (F544): the exclusion holds only for schemes without a spelling habit; homophones that reuse the last variant pass the bar", "F544")

# 2. The mod idea
P = "scripts/PROTOCOL.md"; stage1, wsum = at(P, r"true parsing ranked 42/912"), at(P, r"greedy climb failed the Greek control")
edit("mod idea", "T002", "script", "stage1.py, strict.py, round2.py, scan.py, families.py, wordsum.py; plan in scripts/PROTOCOL.md", at(P, r"^## Round 2"))
edit("mod idea", "F002", "key_numbers", "held-out bits per letter, Voynich / surrogate, round 1: Latin m6 7.063 / 7.093, m7 7.430 / 7.189; Greek m6 8.234 / 8.249, m7 7.518 / 7.513; "
     "Greek numerals m9 8.512 / 8.603; known-key texts 3.45-3.89; bar .3; best gain with one row tag per word .265 (Latin m7), with glyph families .250 (Greek m6)", at(R + "t002_rounds.md", r"\| 1 \| lat \| 6"))
edit("mod idea", "F002", "controls", "surrogate text (order-3 Markov chain of the Voynich); known-key texts recovered in round 1: Latin and Greek m6 and m7 in full, Greek numerals 8 of 9 base signs", "scripts/strict_raw.json (best key per control)")
note("mod idea", "F002", "Note (T483): three parts failed their positive control, so they say nothing about the Voynich. Choosing the parsing by highest H2 ranked the true one 42 of 912 (Latin m6), 80 of 2,442 "
     "(Greek numerals) and 24 of 912 (Greek m6). Word sum (one letter per word) read the Greek control at 7.75 bits by greedy search and 7.69 by annealing, against 3.83 under the true key. "
     "Hebrew in alphabetical order (m6, m7): 581 and 166 wrong keys beat the true one in round 2. T479 (F701) later tested word sum",
     f"{stage1}; {wsum}; {at(R + 't002_stage1.md', 'latin_m6')}; {at(C + 'f002_wordsum.txt', '7.69')}; {at(P, 'Hebrew alphabetical controls failed')}; scripts/round2_summary.json (better_than_truth); F701")

# 3. Missing scripts
inline = "scripts/t483_early_inline.py"
edit("missing script", "T013", "script", f"sonify.py (timed-next); the 57-73% count was inline, recomputed by {inline}", f"{at('scripts/sonify.py', 'timed-next')}; {at(R + 't013.md', '73%')}")
edit("no rule or control recorded", "T013", "rule", "Exploratory; no decision rule was recorded", "tasks.csv T013")
edit("no rule or control recorded", "F013", "controls", "none recorded", "findings.csv F013")
edit("missing script", "T023", "script", f"(inline, not saved); recomputed by {inline}", at(R + "t023.md", "939"))
edit("no rule or control recorded", "F023", "controls", "none recorded; Latin and chant notes were counted for comparison only", at(R + "t023.md", "Latin"))
edit("missing script", "T041", "script", f"(inline on numeral_tables.py, not saved); recomputed by {inline}", at(R + "t041.md", "2/8"))
edit("no rule or control recorded", "F041", "controls", "none recorded", "findings.csv F041")
edit("missing script", "T265", "script", "t265_dials.py", at("scripts/t265_dials.py", r"T265"))
edit("missing script", "T352", "script", "t347_design_sweep.py (designs word2, rest2, core2)", f"{at('scripts/t347_design_sweep.py', 'core2')}; commits 50d4fcd, 0e5973c")

# 4. Later findings that change an earlier one
ST = f"{at('STRUCTURE.md', 'carry no message of their own')}; {at('STRUCTURE.md', 'Left-margin acrostic')}"
for rid in ("F319", "F320", "F321"):
    note("missing correction note", rid, "Correction (F324, F325, F339): read this as a habit at the left margin, not as an acrostic or a key. An opening glyph does not change the rest of its line, openings avoid repeating "
         "the glyph just above, and the column holds too little for an acrostic. Refined by F685 and F710: a few directed pairs carry the link, and in B the gallows avoidance holds only across paragraph breaks",
         f"F324; F325; F339; F685; F710; {ST}")
for rid in ("F393", "F424", "F425"):
    note("solver blind to verbose ciphers", rid, "Note (F436, F456, F468): this uses T351's segmenter, which cannot read the Naibbe cipher (Latin share .12 against a bar of .5) because it does not find its units. "
         "So this refutes only ciphers that write one letter per glyph group, not verbose ciphers like Naibbe", "F436; F456; F468")
note("beyond the audit: later finding", "F362", "Note (F436, F456, F468): the segmenter cannot read the Naibbe cipher, so reading like no language does not exclude verbose ciphers", "F436; F456; F468")
note("beyond the audit: later finding", "F455", "Correction (F688): with the Sworn Book control cleaned, it no longer passes item 2 (z -3.99 in A, -3.68 in B, against -4)", "F688")

# 5. The first 60,000 words of each Bible
cap = at("scripts/slot_types.py", r"len\(words\) >= CAP \* 3"); GEN = "is the first 56,000 letters of Genesis (to about 24:53)"
for rid, extra, ev in [
    ("F538", "\"Bible\" is the first 60,000 of 534,301 words (Genesis 1 to Numbers 2:18); B's text starts at the same word as A's, because the 30,000-word offset applies only to texts of over 200,000 words", at("scripts/t448_abbreviated_latin.py", r"off = 30000")),
    ("F548", "the Latin, Italian and German are the verses of the first 60,000 Latin words (Genesis 1 to Numbers 2:18), not the whole Bible", at("scripts/t452_mix.py", r"^CAP = 60000")),
    ("F540", "each plaintext is the first 56,000 letters of that Bible (Genesis, Latin to about 24:53)", at("scripts/t461_naibbe_state.py", r"vx\.bible")),
    ("F550", "each plaintext is the first 56,000 letters of that Bible (Genesis, Latin to about 24:53)", at("scripts/t466_unfitted.py", r"units_of")),
    ("F554", "the plaintext is the first 56,000 letters of that Bible (Genesis, Latin to about 24:53)", at("scripts/t484_b_follow.py", r"setup\(")),
    ("F555", "the plaintext is the first 56,000 letters of that Bible (Genesis, Latin to about 24:53)", at("scripts/t485_inside.py", r"setup\(")),
    ("F542", "\"Bible\" is at most the first 60,000 words (Latin to Numbers 2:18, Italian to Exodus 39:10)", at("scripts/t456_gates.py", r"vx\.bible\(\"Latin\"")),
    ("F543", "\"Bible\" is at most the first 60,000 Latin words (Genesis 1 to Numbers 2:18)", f"{at('scripts/t460_h2.py', 'panel')}; {at('scripts/t456_gates.py', 'vx.bible..Latin')}"),
    ("F278", "the Latin Bible text is its start, as many words as Voynich B has (about Genesis 1 to 46)", at("scripts/t276_topic_code.py", r"vx\.bible")),
    ("F281", "the Latin Bible text is its start, cut to B's page sizes (about Genesis 1 to 46)", at("scripts/t279_breadth.py", r"vx\.bible")),
    ("F048", "each Bible is its first 30,000 words (Latin: Genesis 1 to Exodus 10:20)", at("scripts/t054_selfcite.py", r"30000")),
    ("F055", "each Bible is its first 30,000 words (Latin: Genesis 1 to Exodus 10:20)", at("scripts/t062_burst.py", r"30000")),
    ("F602", f"the plaintext {GEN}", at("results/t533/t533.md", r"56,000 letters")),
    ("F606", f"the plaintext {GEN}", at("results/t535/t535.md", r"56,000 letters")),
    ("F611", "each Bible plaintext is its first 56,000 letters (Genesis); the Latin letter model is words 20,000-60,000 (Genesis 41 to Numbers 2)", at("scripts/t536_other_plaintexts.py", r"\[20000:\]")),
    ("F614", "each Bible plaintext is its first 56,000 letters (Genesis)", at("scripts/t543_own_model.py", r"vx\.bible")),
    ("F632", "the halves are the first 60,000 words cut in two (Genesis 1 to Exodus 10:20, then to Numbers 2:18), not halves of the whole Bible", at("results/t552/t552.md", r"first 60,000 words"))]:
    note("Bible stops at 60,000 words", rid, f"Note (T483): {extra}", f"{ev}; {cap}")

# 6. Beyond the audit: the ledger points at nothing
for t in T.values():
    n = t["id"][1:].lower()
    if t["status"] != "done" or not ("tNNN" in t["script"] or t["id"] in {"T468", "T470", "T471", "T472", "T476", "T477", "T479", "T480", "T481", "T482"}): continue
    own = sorted(f for f in ON_MAIN if re.fullmatch(rf"scripts/t{n}[a-z]?\d?_[^/]*\.(py|sh)", f)); ev = None
    for f in own:
        hit = next((i for i, l in enumerate(text(f).split("\n"), 1) if re.search(rf"\b[Tt]{n}", l)), None)
        if hit: ev = f"{f}:{hit}"; break
    if not ev: print("no script found for", t["id"], repr(t["script"]), own); continue
    glob = f"scripts/t{n}*.py"; assert any(fnmatch.fnmatch(f, glob) for f in own), t["id"]
    edit("beyond the audit: script is the unfilled 'tNNN' or empty", t["id"], "script", glob, ev)
edit("beyond the audit: script is the unfilled 'tNNN' or empty", "T474", "script", "scripts/t347_design_sweep.py", at("results/t474/run.sh", "t347_design_sweep"))
edit("beyond the audit: script names no such file", "T499", "script", "scripts/t470_long_signs.py", f"issue #115 (run commands); {at('results/t499/o3_16000000_32_n0.log', '^## T470')}")
edit("beyond the audit: script names no such file", "T563", "script", "scripts/t563*.py; reruns scripts/t562_inner_lift_dose.py", at("scripts/t563_inner_lift_rerun.py", r"t562_inner_lift_dose"))
edit("beyond the audit: result file does not exist", "F683", "result_file", "results/t600/controls.md", at("results/t600/controls.md", r"64\.0"))
edit("beyond the audit: result file does not exist", "F693", "result_file", "results/t615/controls.md", at("results/t615/controls.md", r"14\.0"))
for rid, new, path, pat in [("F562", "results/t465/run.log", "results/t465/run.log", r"f=0\.40 detected 8/20"), ("F585", "results/t496/control.log", "results/t496/control.log", r"f=0\.20: rule 13/20"),
                            ("F594", "results/t520/control_v2.log, results/t520/power.log", "results/t520/power.log", r"f=0\.09"), ("F610", "results/t528/score.log, results/t528/control.log", "results/t528/score.log", r"0\.73851")]:
    edit("beyond the audit: result file is the plan, without results", rid, "result_file", new, at(path, pat))
for t, h, d in [("T245", "ad89c98", "2026-12-19"), ("T344", "980c5e8", "2026-12-19"), ("T346", "3d4b995", "2026-12-20"), ("T352", "50d4fcd", "2026-12-20"), ("T354", "4ba479b", "2026-12-20"), ("T435", "8568261", "2026-12-21"),
                ("T437", "6c5bd2c", "2026-12-21"), ("T445", "dd68ed1", "2026-12-21"), ("T552", "21e2c21", "2026-12-21"), ("T558", "21e2c21", "2026-12-21"), ("T560", "21e2c21", "2026-12-21")]:
    edit("beyond the audit: done, but no completion date", t, "completed", d, f"commit {h}, the first with status done")

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, ["file", "id", "column", "old", "new", "evidence"]); w.writeheader(); w.writerows(ROWS)
print("| Defect | Cells |\n|---|---:|"); [print(f"| {k} | {n} |") for k, n in KIND.items()]; print(f"| All | {len(ROWS)} |")
