# T904 · Label findings after restoring unreadable words

**Supported.** The T409 comparison of label endings with running text
changes in both readings. This flip depends on counting unknown ends as
nonmatches. It does not show how the scribe closed an unreadable word.

## F433 · The closing comparison crosses its lower bound

T409 asks whether a label ends in y, n, r, l, m, s or g. The reference is the
central 99% of matched running-text draws. A label with an unknown ending
adds one to the denominator and nothing to the closing count. A label with
a readable ending can still contribute to the numerator.

| Reading | Labels before → restored | Unknown first | Unknown last | Closing share before → restored | Restored interval | Call before → restored |
|---|---:|---:|---:|---:|---:|---|
| ZL3b | 1,072 → 1,093 | 1 | 11 | .924 → .912 | .922–.957 | as text → less |
| IT2a | 945 → 959 | 3 | 5 | .924 → .918 | .924–.961 | as text → less |

The [paired rows](f433.csv) retain the producer's two-glyph minimum, matching
pools, seed and drawing treatment. All nonlabel words match the original.
T898's sample also includes one-glyph words and broader locator coverage.
Its unreadable counts therefore differ. No alternative spellings are inferred.

## Decisions

| Finding | Native | Restored | What changed |
|---|---|---|---|
| [F200](f200.csv) | supported | supported | Initial o in 52.5% → 52.6% of ZL labels |
| [F201](f201.csv) | refuted | refuted | Zodiac 8/11 and other 25/32 in both |
| [F205](f205.csv) | replay miss | withheld | Unordered type pool |
| [F433](f433.csv) | as text | less | Both readings below the matched lower bound |
| [F488](f488.csv) | supported | supported | Glyph count association .350 → .344 in ZL and .330 → .337 in IT |
| [F609](f609.csv) | undecided | undecided | Ring length vs position +.1649 → +.1672, first label hits stay at 28/32 |
| [F638](f638.csv) | refuted | C0 stop | Locus order +.1672 differs from +.1649 by more than .0005 |
| [F696](f696.csv) | undecided | undecided | The pharmacy comparison remains unchanged |
| [F821](f821.csv) | labels carry it | pair count stop | ZL 643 → 665 and IT 663 → 682 pairs |
| [F947](f947.csv) | refuted | structure stop | Usable ring labels 355 → 360 |
| [F954](f954.csv) | supported | inventory stop | Both word totals change as in F433 |

Six findings reached a paired decision. Five stayed the same. Four other
restored inventories failed a producer check. F205 stopped on native replay.
None of the five stops establishes how the original claim would fare.

The sample column in each file gives the unit count, then the counts with
unknown first and last glyphs. F200, F201, F433, F696 and F954 count words
before matching or multiword selection. F488 counts concatenated labels.
F609, F638 and F947 count usable ring labels. F821 counts usable first
words. A label can have an unknown interior and two known ends.

F488 retains T432's archived control decision and advances the random stream
through its native control draws. The T527 and T559 control simulations have
separate seeds. Their recorded controls stay fixed. T559's sample-specific
C0 check is applied anew. F821 uses T726's native running-text reference
and fixed pair count. F947 checks the entire T527 structure. F954 checks
T840's word total before a restored multiword contrast.

## Scope

[Coverage](coverage.csv) classifies every finding through F987. The ledger,
plan, script and import hits are search aids. Several scripts use “label” for a
class name or random seed. A helper can serve multiple analyses. The
[plan](plan.md) limits the decision to original scored manuscript producers
that use label text. T482 already counts words with question marks. T495
uses locus geometry. F407, F674 and F924 are outside the audit.

### Native reproduction stop

F205 tests the remainder after dropping initial o. It uses an unordered set for running types before a within-length permutation.
The original input count and both shares reproduce. Its p differs at the
printed precision. The first replay is [recorded](f205.csv) and no restored
score was computed. The order entering a seeded permutation can differ across
processes. A fresh run may therefore give another value. The guard stays closed.

| F205 | Types | Label share | Matched share | p |
|---|---:|---:|---:|---:|
| Archived | 380 | 43.7% | 47.8% | .9240 |
| First native replay | 380 | 43.7% | 47.8% | .9220 |

### Controls

The [fixtures](fixtures.csv) and [inventory check](gate.csv) were committed
at 76826111 before variants. An initial fixture exposed a check that assumed
every atomic glyph was a single character. The corrected predicate checks
the length before reading a code point. Dropping placeholders fails the
length check. The control matches T898's full label totals and its words
with explicit marks in both readings.

## Replay

Use the audit branch at its root with the project Python. The commands read local
source data. The checks compare the saved tables byte for byte. Omit `--verify`
to regenerate. Keep the frozen ledger and source revisions for the inventories.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t904_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t904_core.py "$REPO" "$DATA/bible" scripts "$DATA" 200 201 433 696 --verify
nice -n 10 python3 -I -B scripts/t904_zodiac.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t904_repaired.py "$REPO" "$DATA/bible" scripts "$DATA" 947 954 609 638 821 --verify
```

The intentional mutation must exit nonzero.

```sh
nice -n 10 python3 -I -B scripts/t904_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=drop
```

The F205 guard miss is a historical observation. It is excluded from the
byte comparison. The following optional command prints only a native replay
and leaves the original record untouched.

```sh
nice -n 10 python3 -I -B scripts/t904_core.py "$REPO" "$DATA/bible" scripts "$DATA" 205
```
