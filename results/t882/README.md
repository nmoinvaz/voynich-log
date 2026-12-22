# T882 · One-glyph words in the second slot

**Untestable.** IT2a recovered the planted effect in 157 trials, three short of the required minimum.
Both readings cleared the exact power bound. The [plan](plan.md) requires the simulated check too.
Neither the observed position count nor the sensitivity excluding lines with commas or drawing gaps was measured.

## Controls

For each qualifying line, fix the short interior positions and how many hold a single glyph.
If k of n short words are single glyphs, the second word has probability k/n under uniform exchange.
Convolve the independent line distributions for X, the number of single-glyph second words.
The plant doubles the odds within a line. Lines with no variation stay fixed.

| Reading | X cutoff | Null calls / 200 | Exact false-call rate | Plant calls / 200 | Exact power |
|---|---:|---:|---:|---:|---:|
| ZL3b | 73 | 8 | .034923 | 187 | .959463 |
| IT2a | 31 | 14 | .049619 | 157 | .826619 |
| Required | | ≤16 | ≤.05 | ≥160 | ≥.80 |

The [trials](trials.csv) use the registered seed 882. No seed or cutoff was changed.
Both [margin](margins.csv) hashes matched. The small exhaustive permutation check and token fixtures
passed. Moving the second slot in the fixture failed as expected.

## Coverage

Use T442 numeric P lines on ZL A/B pages. Split at commas and both drawing marks. T409 gives the glyph
lengths. Apply the following exclusions in order. The first and last words cannot serve as peers.

| Lines or slots | ZL3b | IT2a |
|---|---:|---:|
| Fewer than seven words | 1,047 | 1,068 |
| Any unreadable word | 220 | 56 |
| Second word longer than two glyphs | 2,365 | 2,564 |
| No other short interior word | 157 | 162 |
| Kept lines | 235 | 173 |
| Kept lines with both lengths | 114 | 59 |
| Single-glyph slots among all kept interiors | 172 | 68 |

## Replay

From the worktree root, set REPO to the local voynich-research checkout and DATA to the local dl directory.
Use the project Python environment. The first command verifies all CSV files and exits 2 for the power stop.
Omit --verify to regenerate. The second command deliberately fails the slot fixture.

```sh
nice -n 10 python3 -I -B scripts/t882_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t882_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=slot
```
