# T939 · Do sheets favor recto or verso in P-line count?

**Refuted at the tested strength.** More sheets favored recto, but the
difference was consistent with equal odds. With 39 untied sheets, the
[registered test](plan.md) required at least 27 wins for either side.
The controls tested a 4:1 preference. A smaller imbalance remains possible.

| Reading | Recto wins | Verso wins | Ties | Two-sided p | Role |
|---|---:|---:|---:|---:|---|
| ZL3b | 23 | 16 | 7 | .3368 | Decides |
| IT2a | 23 | 16 | 7 | .3368 | Sensitivity |

The [leaf counts](leaves.csv) differ only on f106r. ZL3b includes a
[record at f106r.29](records.csv) absent from IT2a. That sheet still
favors recto in both readings. They describe the same manuscript layout.

| Reading | f106r | f106v | Sheet T/4 rectos | Sheet T/4 versos |
|---|---:|---:|---:|---:|
| ZL3b | 47 | 47 | 98 | 96 |
| IT2a | 46 | 47 | 97 | 96 |

## What the comparison measures

Unlike [T787](../t787/REPORT.md), which measured absolute differences,
this test counts which side has more running text lines. The unit is a
[sheet](sheets.csv), identified by quire and sheet number. Sum all eligible
rectos and all eligible versos on that sheet. Drop ties. A one-line lead
and a large lead each receive one vote.

| Inventory in each reading | Count |
|---|---:|
| Eligible leaves | 81 |
| Sheets with two eligible leaves | 35 |
| Sheets with one eligible leaf | 11 |
| Total sheets | 46 |

[Exclusions](excluded.csv) list the ordinary recto candidates omitted
before grouping. The comparison matches hand, language and illustration
type within each leaf. Drawing area can still differ. Counts concern P
records, which can differ in physical length and number of words.

## Checks

The [gate](gate.csv) was committed at 7fa25135 before the signs were
counted. The [original T787 totals](baseline.csv) reproduced, and both
[unordered inventories](inventory.csv) matched the pilot hashes. The
[margin table](margins.csv) stores the smaller and larger counts in
ascending order.

All faces on one sheet flip together. The test treats sheets as independent.
The [exact result](score.csv) uses twice the smaller inclusive binomial
tail, capped at one. Summing both extreme tails by repeated fair flips
gave the same fraction. Toy tests exhaust joint flips with ties and
opposed leaves and reject a reversed leaf.

| Reading | False calls / 200 | Recto recovered / 200 | Verso recovered / 200 |
|---|---:|---:|---:|
| ZL3b | 8 | 191 | 193 |
| IT2a | 4 | 194 | 194 |

The exact false-call probability was .02370. Correct-direction power
was .96450 for either plant. The [trials](trials.csv) use only the
unordered totals. After scoring, a check of differing records initially
stopped on a missing Counter import. Restoring it produced the record
table and reproduced the same signs and probabilities.

## Replay

Run from the branch root with the cached files. The score stage also
checks the gate. Omit `--verify` to regenerate the named stage.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t939_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t939_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

The following mutation must fail at the opposed-leaf check.

```sh
nice -n 10 python3 -I -B scripts/t939_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=face
```
