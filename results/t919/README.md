# T919 · What changes when the faces of a leaf stay together?

**Exploratory. Supported under the registered rule.** One of the four
producers changes its call. In T704 variant ii, which omits paragraph
first lines, the A interval now includes zero. B already included zero.
The rule therefore labels the pattern “display lines.” This change in
precision does not establish that display lines cause the effect.

| Study | Original page call | Whole-leaf call |
|---|---|---|
| T667 last word | between | between |
| T688 interior slope, A and B | flat / flat | flat / flat |
| T697 first third | word 2 | word 2 |
| T704 first word | mixed | display lines |

All original intervals and calls reproduced first. Every point estimate
is identical under both resampling schemes. [All cells](intervals.csv)
give the scales, coverage, singleton counts, endpoints and threshold
checks. [Calls](calls.csv) keeps T688 in A then B order.

## Only one threshold crossing

| T704 ii | Lines | Pages | Leaves | Singletons | Mean D | Page 95% | Leaf 95% |
|---|---:|---:|---:|---:|---:|---|---|
| ZL A | 672 | 114 | 54 | 0 | +.083126 | +.008126 to +.158806 | −.000033 to +.170522 |
| ZL B | 1,087 | 82 | 40 | 2 | +.023139 | −.047031 to +.093754 | −.039971 to +.089755 |

T704 iii removes initial y or t throughout the line. Variant iv excludes
lines starting with either glyph. Both variants stay positive in A and B.
Once ii includes zero in both sections, those facts satisfy T704's
display-lines rule. A zero-crossing interval leaves a positive effect
plausible.

## Draw noise · descriptive, outside the rule

After the registered result was seen, the lower A endpoint was close enough
to zero to warrant [a larger simulation](descriptive.csv). The sign survives.
Both runs use seed 663 and reproduce the first 2,000 draws' endpoints. The
larger run extends that stream. It is not an independent replication.

| ZL A ii | Draws | 2.5th percentile | 97.5th percentile | Fraction at or below zero | Simulation SE of fraction |
|---|---:|---:|---:|---:|---:|
| Pages | 1,000,000 | +.005735 | +.159418 | .017663 | .0001317 |
| Leaves | 1,000,000 | −.003916 | +.170773 | .030644 | .0001724 |

The last column is binomial Monte Carlo error conditional on these samples.
It measures uncertainty in the simulated fraction. It says nothing about
how precisely the scribe's behavior has been estimated.

## Checks and scope

The [plan](plan.md) was committed at 5f157f65. The [gate](gate.csv) at
a892d02f matched exact equal-weight binomial enumeration for four paired
leaves. The singleton draws and endpoints agreed exactly, and removing
a face tripped the identity check. The approved four-leaf toy replaces
a two-leaf idea whose 95% intervals would tie even with perfect pairing.

Page intervals use T663's 2,000-draw percentile bootstrap. The alternative
changes only the IDs supplied to that helper. All panels of a numeric folio
within a section share one draw. A singleton has only one represented page
ID. Each draw weights a sampled block by its number of eligible lines.
The paired T697 contrasts share the same ordered IDs and seed. No test of
independence between leaves is implied.

The original producer functions reconstruct ZL records and SDs. Ordinary
panel thresholds come from the archived T667 and T688 main tables. The
precision check rejects a comparison within .000001 of those rounded
limits. Gates and ordinary results remain fixed.

## Replay

Use the audit branch at its root with the project Python. The commands read local
source data. The checks compare the saved tables byte for byte. Omit `--verify`
to regenerate. Keep the frozen ledger and source revisions for the inventories.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t919_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t919_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t919_noise.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

The intentional mutation must exit nonzero.

```sh
nice -n 10 python3 -I -B scripts/t919_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=drop
```
