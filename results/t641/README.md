# T641 · Five manuscripts lack power for the planted shortage

**No verdict on ordinary scribes.** The [registered panel](plan.md) met the sample requirements.
The controls failed before measurement. We computed neither the observed opening shares nor
the secondary adjacent-line comparison. Dropping the five failures would leave only three
Latin manuscripts and select for favorable word distributions.

[Per-manuscript controls and exclusions](t641.md) · [Sources, rights and versions](sources.md)

| Check | Result |
|---|---:|
| Prose manuscripts | 12 |
| Latin manuscripts | 8 |
| Physical text lines | 13,692 |
| Within-line shuffles flagged | 0 / 240 |
| Witnesses recovering every plant | 7 |
| Witnesses with no feasible shortage | 5 |

The issue requires both a ratio and a deviation in shuffle standard deviations. For a letter
with expected count E, the first integer at or below the shortage threshold is floor(0.4 E).
In L1, L3, L5, L6 and L7 even the largest attainable absolute z at that crossing falls below
five. The report gives this maximum over letters with at least 100 words, excluding targets
below the number of lines containing only that initial. No eligible pair could be planted.
Their zero recoveries record infeasibility under the plan. A more extreme shortage could
score higher, but moving more words would change the control.

## Unmarked continuations

The XML does not consistently identify splits. The filter excluded 30.9% of later lines'
initial tokens, ranging from 25.6% to 49.3% across manuscripts. A surviving second token
becomes the opener. The counts below allocate each exclusion to the first applicable rule.

| Item | Count |
|---|---:|
| Block or marked paragraph starts set apart | 370 |
| Remaining lines before filtering | 13,322 |
| Explicit split mark at preceding line end | 345 |
| Joined word more common in the reference vocabulary | 1,190 |
| Unattested initial token after an unpunctuated line | 2,580 |
| Lines left without a token | 17 |
| Later lines available for controls | 13,305 |

Most exclusions depend on the vocabulary. They could remove genuine rare words, especially
where abbreviations or spaces vary. Common word fragments can survive. ALTO block starts
also approximate page starts, and unlabeled paragraph breaks remain in the later lines.
A larger sample with explicit split annotation would address both power and segmentation.

## Reproduction

Use the pinned local files described in [sources](sources.md) and the T632 checkout.
Run from the worktree root with NumPy installed.

```sh
nice -n 10 python3 -I -B scripts/t641_ordinary.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```

The registered stop exits with status 1 and prints `control gate failed` on standard error.
Standard output matched [the report](t641.md) byte for byte on a fresh run. Both T632 tables
matched at published precision using T632's reader and calculation. This checks reproduction
and shares their assumptions. The invented split fixture and planted synthetic lines passed.
Appending any of the following options raised the indicated earlier error in a separate run.

| Mutation | Error |
|---|---|
| `--mutate=keep-split` | split fixture failed |
| `--mutate=no-plant` | plant fixture failed |
| `--mutate=zl` | T632 printed rows differ |
| `--mutate=hash` | input hashes differ |
| `--mutate=inventory` | line inventory mismatch for L1 |
