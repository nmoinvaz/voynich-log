# T775 plan

Filed in #378. Exploratory: the 4% was seen after T774's scoring. This plan was written before the gate and before any T775 line-2 share was computed.

## Units

Every paragraph line from the second on. T774's reader: T762's `written` words, T767's paragraph split, `<%>` mark needed. All heads. ZL3b-n decides, IT2a-n beside. A, B and pooled; gallows heads and other heads.

A unit carries the first-glyph class of the line above (T658's classes; t, k, p, f apart) and whether it opens on q.

## Main comparison

The filed rule takes "lines whose opener above is not o, d or s" and holds them to line 2's upper class mix. That only works if both sides drop o, d and s, so both do. The o, d, s set is read from T707's pairs.

- O: line-2 units that open on q.
- E: for each upper class, line-2 units times the later lines' q share under that class, summed. A class with no later line leaves both sides.
- Test: openers exchanged within paragraph inside each upper class, 10,000, Random(775), lower tail. The exact distribution is printed beside.
- Interval: O/E over 2,000 page draws.

Beside: line 2 against all later lines, raw, exchanged within paragraph. Also both under T707's own paragraph reader.

## Units per upper class

Counted before any line-2 share. These are the script's counts from the gate; the first commit's quick count kept lines with an unreadable opener and was off by a few. `C` is ch, `H` is sh, `X` any other glyph. "Can move" means the paragraph has a later line under the same class.

The later-line row for q counts line 3s below a line 2 that opens on q. It carries a trace of line 2's q share, which T774 had already shown.

| Upper class | ZL3b line 2 | ZL3b later | ZL3b can move | IT2a line 2 | IT2a later | IT2a can move |
|---|---:|---:|---:|---:|---:|---:|
| p | 336 | 32 | 13 | 336 | 31 | 13 |
| t | 161 | 185 | 33 | 177 | 176 | 37 |
| k | 77 | 22 | 4 | 78 | 20 | 3 |
| f | 32 | 2 | 1 | 32 | 2 | 1 |
| q | 25 | 428 | 7 | 25 | 432 | 8 |
| X | 21 | 70 | 1 | 3 | 73 | 0 |
| y | 8 | 423 | 2 | 7 | 414 | 2 |
| H | 3 | 152 | 1 | 5 | 150 | 2 |
| C | 1 | 97 | 0 | 1 | 95 | 0 |
| o (dropped) | 21 | 400 | 8 | 22 | 400 | 9 |
| s (dropped) | 11 | 304 | 3 | 12 | 291 | 3 |
| d (dropped) | 11 | 474 | 3 | 13 | 470 | 3 |

So the filed exchange can move few line-2 units. Line 2 mostly sits under a gallows, and a later line rarely opens on the same one.

## Gate

20 copies. Each line-2 q flag is redrawn at half its class's later share. Line 2's own openers are never read. Found means p < .01, the level the place effect needs. 16 of 20 must be found in both readings, else the verdict is untestable. Copies at the full share count false calls.

The gate also sizes two exchanges that were not filed, within page and within language (both inside upper class). They decide nothing.

## Verdict

- **Untestable:** the filed gate fails in either reading.
- **Place effect:** O/E under .5 and p < .01 in ZL3b and IT2a.
- **Chain alone:** p >= .05 in both.
- **Mixed:** anything else.

## Run

`scripts/t775_run.sh fixture|gate|score|report`. The fixture passes; each of `--mutate=quppers|last|strata|rate|level|hits|mark|match` fails it.
