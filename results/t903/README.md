# T903 · Parsing choices left out of local plans

**Supported.** Eight producers outside the three known cases change a
decision input. No completed comparison changes its verdict. Most alternatives
stop at an earlier check, so the result does not establish stability across
all readings.

| Census at 39d5d1af | Count |
|---|---:|
| Tasks T840 through T898 | 59 |
| Out of scope | 33 |
| Positive controls only | 3 |
| Structural producers without lexical input | 2 |
| Producers replayed | 21 |
| Producers with at least one moving result | 8 |
| Producers with at least one stop | 14 |

### Which conventions matter?

Each cell counts producer comparisons. One producer can appear on multiple rows.
The [census](census.csv) lists every in-scope producer, including unchanged rows.

| Alternative | Moved | Unchanged | Stopped | Producers with a move |
|---|---:|---:|---:|---|
| Letters instead of compound glyphs | 3 | 3 | 7 | T842, T889, T896 |
| Change apostrophe treatment | 5 | 5 | 11 | T843, T848, T865, T875, T896 |
| Mark bracket words unreadable | 1 | 1 | 12 | T890 |
| Mark braced words unreadable | 4 | 1 | 14 | T843, T848, T889, T890 |
| Join at commas | 4 | 5 | 5 | T843, T848, T875, T889 |
| **All** | **17** | **15** | **49** | **8 distinct producers** |

### Examples from each moving producer

| ZL decision input | Alternative | Native | Changed | Both calls |
|---|---|---:|---:|---|
| [T842](t842.csv) X | Letters | 1,667 | 1,669 | refuted |
| [T843](t843.csv) rho | Join commas | −.3176 | −.3017 | supported |
| [T848](t848.csv) B rho | Join commas | −.2453 | −.2345 | supported |
| [T865](t865.csv) B delta | Strip apostrophes | .0506 | .0517 | refuted |
| [T875](t875.csv) head p | Join commas | .4247 | .4583 | refuted |
| [T889](t889.csv) head matches | Letters | 42 | 65 | undecided |
| [T890](t890.csv) p/f observed | Brackets unreadable | 291 | 280 | undecided |
| [T896](t896.csv) r contrast | Letters | .4724 | .4996 | refuted |

The T889 change is a useful warning. Counting letters increases both the
observed matches and their null expectation, from 25.35 to 49.08. Quoting
only the added matches would miss that change in the comparison.

## What the audit can establish

The [plan matrix](plans.csv) lists every task in the frozen range. Delegated
means the plan names a reader or a prior method but does not spell out the
choice locally. Silent means it gives neither. Both count as unstated here.
A documented parser can make a result fully reproducible when a plan is
incomplete. These alternatives are sensitivity probes, with no claim that any
particular reading better represents the ink.

The [fixtures](fixtures.csv), [positive controls](controls.csv) and [plan](plan.md)
were frozen at a7f01a09. The common check reads the archived independent review
outputs for the three known mismatches. It checks both literal S values, the
apostrophe contrast in D, and the strict markup counts. None contributes to the
verdict. The deliberate comma error failed the fixture.

The [effects](effects.csv) table pairs each moving result with its baseline.
Individual tables use the field order in the producer's saved results for
the selected statistics. Each row varies just one choice in memory. Hashes
identify the unchanged source files. Scratch copies hold output tables. No
control threshold is recalibrated. A frozen-sample [stop](guards.csv) prevents a
decision about that variant. It gives no evidence of stability or a flip.

T850 reads frozen totals from T841 rather than parsing new lines. Unchanged
T850 replays therefore reflect its input contract. T885 and T886 use paragraph
marks and line identifiers directly. None of the five word-level conventions
can affect their input. T880 decides on FG2a and CD2a. T840 and T847 audit
earlier inventories. These are listed separately in the matrix.

### Implementation notes

The first T863 and T897 attempts changed compound handling in synthetic controls.
The final bindings restrict the change to the manuscript inventory. A first
T897 scratch layout also lacked the sibling T847 reference. Restoring the
read-only reference resolved it. All original control checks remain in place.

T842 and T854 were first run with their secondary tables. The replay omits
those tables, which use independent streams and never enter the calls.
The same primary scores, native checks, recounts and guard messages are required.
For T848 and T865 only the manuscript score block is needed. T806-based
readers that normally remove apostrophes retain them in the alternate arm.
Where a reader already retains the mark, the alternate arm removes it.

## Replay

Use the audit branch at its root with the project Python. The commands read local
source data. The checks compare the saved tables byte for byte. Omit `--verify`
to regenerate. Keep the frozen ledger and source revisions for the inventories.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t903_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t903_driver.py "$REPO" "$DATA/bible" scripts "$DATA" 841 849 850 853 860 861 862 863 876 888 897 898 --verify
nice -n 10 python3 -I -B scripts/t903_other.py "$REPO" "$DATA/bible" scripts "$DATA" 843 848 865 889 890 896 842 854 875 --verify
nice -n 10 python3 -I -B scripts/t903_report.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

The intentional mutation must exit nonzero.

```sh
nice -n 10 python3 -I -B scripts/t903_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=comma
```
