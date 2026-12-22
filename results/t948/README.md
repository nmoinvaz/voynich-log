# T948 · Marginal signs on f49v and f76r

**Supported for comparable plain signs.** The 1998 E6 F reading agrees
with ZL3b at 23 of 25 comparable positions (92%). The pooled threshold
was 90%. Coverage on f49v was exactly at the 80% minimum. Both differences
were on that page.

| Page | Positions | Plain in ZL3b | Comparable | Coverage | Exact matches | Agreement |
|---|---:|---:|---:|---:|---:|---:|
| f49v | 26 | 20 | 16 | 80.0% | 14 | 87.5% |
| f76r | 9 | 9 | 9 | 100% | 9 | 100% |
| Both | 35 | 29 | 25 | 86.2% | 23 | 92.0% |

The [exceptions](exceptions.csv) show the limits of the result. At
f49v ordinal 3, E6 F gives `s` and ZL3b gives `r`. At ordinal 8 the
readings reverse. All four plain ZL3b signs excluded from comparison
are `e` where E6 F has `*`. This leaves the result sensitive to which
signs can be compared.

Six further ZL3b positions have high codes. E6 F gives `*` at four and
plain signs at two. Counting the latter two as literal unit comparisons
gives 23 matches in 27 (85.2%). This descriptive count does not map the
high codes to letters. The [decision](call.csv) uses only plain signs.

## Editions and witnesses

| Edition | F comparable | F exact | Agreement |
|---|---:|---:|---:|
| E3 | 26 | 22 | 84.6% |
| E4 | 25 | 23 | 92.0% |
| E5 | 25 | 23 | 92.0% |
| E6 | 25 | 23 | 92.0% |

The answer depends on the edition. The [registered rule](plan.md)
designated E6 F alone before matching. Earlier F rows and all other
witness codes are descriptive. The [full table](summary.csv) includes
both pages separately for each witness, even when an edition's witness
has no column records. The files can share readings. This census cannot
establish transcription accuracy or independence.

## How positions were matched

The [ZL inventory](inventory.csv) pairs each L0 record immediately before
an =P0 record with the ordinal of that P record among all P records on
the same page. The [historical comparison](positions.csv) uses that
ordinal as the number in the .L. locator. No sign content or running
text was used for alignment. ZL primary alternatives follow T442.
T748 removes interlinear comments and alignment padding. Case is
preserved. Each high code is one unit.

An absent key is missing. More than one record at the key is ambiguous.
An empty reading or one containing `?`, `%`, `*` or an internal break
is classed as unreadable for this audit. The table also distinguishes
multiple units and nonplain single units. Equality fields count only
positions eligible for their respective comparison. There were no
[extra historical keys](extras.csv) outside the frozen positions.

## Checks and replay

The [file digests](hashes.csv) include the compressed files used and
the other files checked by [T748's manifest](../t748/sources.md).
The gate was committed at e77a5329 before historical matching. It
checked the ZL inventory, a synthetic identity round trip, skipped
ordinals, omitted and duplicate signs, a changed letter, alignment
padding, high codes and the inclusive cutoffs. Both stages replayed
byte for byte.

The first standalone shift command ran the normal gate because an
import replaced its option with `--page`. The built-in shift test
did catch the error. Saving the options before imports fixed both
the standalone mutation and replay switches. The forced shift then
failed at ordinal identity, a corrupted replay was rejected and the
original gate tables reproduced before any historical comparison.

Run from the branch root with NumPy and the cached sources. Omit
`--verify` to regenerate the named stage. The score verifies the gate.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t948_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t948_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

This intentional shift must fail at ordinal identity.

```sh
nice -n 10 python3 -I -B scripts/t948_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=shift
```
