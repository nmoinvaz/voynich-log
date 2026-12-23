# T1640: do paragraph-opening lines make the down-page drift?

**Verdict: supported** (GC2a, deciding). With every paragraph's first line dropped, `o` words still sit lower
on their page than their `qo` twins, and `t` words higher than their `k` twins. **The call is at the edge:**
`o` / `qo` clears its bar by .0002, and a single 1,000-shuffle null passes it in 63 of 100 other seeds.
Without that pass the verdict would be mixed. Exploratory IT2a reads mixed. Rule and choices:
[plan.md](plan.md).

## Controls (scored first, first lines dropped)

Planted .05 in line rank, in the tested direction. Bars: at least 18 of 20 planted copies above q99, at most
1 of 20 unplanted.

| File | Pair | Twin pairs | Mean planted D | Mean q99 | Planted pass (bar 18) | Unplanted pass (bar 1) | Gate |
|---|---|---:|---:|---:|---:|---:|---|
| GC2a | ch / sh | 11 | .0469 | .0287 | 19 | 0 | passes |
| GC2a | o / qo | 20 | .0468 | .0242 | 20 | 0 | passes |
| GC2a | t / k | 20 | .0482 | .0272 | 20 | 0 | passes |
| IT2a | ch / sh | 12 | .0555 | .0290 | 20 | 0 | passes |
| IT2a | o / qo | 21 | .0491 | .0238 | 20 | 0 | passes |
| IT2a | t / k | 19 | .0517 | .0279 | 19 | 1 | passes |

## Deciding values (GC2a, 186 pages, 3,202 lines after 742 opening lines are dropped)

D is the A-form mean line rank minus the B-form mean, 0 at the top of a page and 1 at the bottom. `ch` and
`o` are expected above 0, `t` below 0. A pair passes beyond its q99 bar. "Refuted" needs no pair beyond q95.

| Pair | A | B | D | Bar q95 | Bar q99 | p | Twins in the direction | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ch / sh | .4847 | .4603 | +.0244 | +.0201 | +.0285 | .026 | 7/11 | beyond q95 only |
| o / qo | .4767 | .4519 | +.0247 | +.0178 | +.0245 | .011 | 13/20 | passes |
| t / k | .4230 | .4640 | -.0410 | -.0221 | -.0294 | .001 | 13/20 | passes |

Two pairs pass: supported.

## How thin the `o` / `qo` pass is (post hoc, decides nothing)

Exactly 10 of the 1,000 null values reach D, the most a pass allows. After the score,
`scripts/t1640_posthoc.py` drew 100 more nulls of 1,000 ([posthoc.md](posthoc.md)).

| Opening lines | D | Nulls that pass it | p over 100,000 orders | Std error |
|---|---:|---:|---:|---:|
| `<%>` or `@` (deciding) | +.0247 | 63/100 | .0094 | .0003 |
| `<%>` only | +.0246 | 61/100 | .0095 | .0003 |

The long-run p is under .01, by about two standard errors. The planned seed happens to fall on the passing
side for the deciding reading and on the failing side for `<%>` only.

## GC2a with first lines kept (not deciding, no gate)

| Pair | Own pair list: D | q99 bar | Deciding pair list: D | q99 bar | Dropped, same list |
|---|---:|---:|---:|---:|---:|
| ch / sh | +.0342 | +.0232 | +.0411 | +.0243 | +.0244 |
| o / qo | +.0193 | +.0196 | +.0212 | +.0218 | +.0247 |
| t / k | -.0431 | -.0229 | -.0420 | -.0258 | -.0410 |

On the same pair list, dropping the opening lines leaves `t` / `k` as it was, does not lower `o` / `qo`, and
takes about 40% off `ch` / `sh`. That last drop has no test of its own.

## Other readings (not deciding, no gate, seed 1640)

| Reading | ch / sh D | o / qo D | t / k D | Pairs beyond q99 | Would read |
|---|---:|---:|---:|---:|---|
| Deciding | +.0244 | +.0247 | -.0410 | 2 | supported |
| Only `<%>` opens a paragraph | +.0244 | +.0246 | -.0408 | 1 | mixed |
| Page top and after `<$>` open one too | +.0243 | +.0250 | -.0413 | 2 | supported |
| Pages need 8 lines after the removal (171) | +.0232 | +.0275 | -.0391 | 2 | supported |
| `!` words kept | +.0236 | +.0247 | -.0409 | 2 | supported |

`ch` / `sh` is beyond q95 and short of q99 in every row.

## IT2a (exploratory, decides nothing)

| Pair | D, first lines dropped | q95 bar | q99 bar | Result | D, kept (own list) |
|---|---:|---:|---:|---|---:|
| ch / sh | +.0181 | +.0209 | +.0295 | short of q95 | +.0344 |
| o / qo | +.0164 | +.0179 | +.0241 | short of q95 | +.0159 |
| t / k | -.0446 | -.0203 | -.0282 | passes | -.0405 |

Mixed. The kept column equals T1615's D to four places. On IT2a neither `ch` / `sh` nor `o` / `qo` reaches
q95 once the opening lines are gone.

## Share of `p` and `f` among gallows letters (GC2a, not deciding)

| Line rank | First lines kept | First lines dropped |
|---|---:|---:|
| 0.0 to 0.2 | .153 | .023 |
| 0.2 to 0.4 | .089 | .029 |
| 0.4 to 0.6 | .102 | .029 |
| 0.6 to 0.8 | .107 | .029 |
| 0.8 to 1.0 | .057 | .027 |

Opening lines hold .322 and other lines .027. The fall in `p` and `f` down the page is the opening lines.

## How far this goes

- `t` / `k` is the firm value: the same with and without opening lines, in both files.
- `o` / `qo` is not made by opening lines, but its size is near what 1,000 shuffles can separate from q99.
- `ch` / `sh` is weaker without opening lines: short of q99 on GC2a and of q95 on IT2a.
- This is a measure of word position. It gives no cause and no reading.

## What the plan got wrong

- It gave no allowance for the Monte Carlo error of q99, and one deciding value sits inside it. Both
  readings are above. The bar and the seed are unchanged.
- The two readings of "opening line" (`<%>` or `@`, and `<%>` only) give different verdicts at seed 1640.
  The difference is the same Monte Carlo edge: the post hoc pass rates are 63 and 61 of 100.
- The input digests for the T442b table and `t442_ivtff.py` are of the checked-out files, which have CRLF
  line ends. The committed files give `688e8b0a...` and `0a5eb942...`, the digests T1600 logged.
- The planted copies average .047 to .056, not .05, as in T1615. No gate is near its bar.
- The post hoc check is not in the plan.

## Commands

From the repository root, Python 3.10 standard library, one process at below-normal priority. `<dl>` is the
download folder and `<scratch>` a temporary one.

| Command | Exit |
|---|---:|
| `python -B -s scripts/t1640.py check` | 0 |
| `PYTHONHASHSEED=0 python -B -s scripts/t1640.py pairs <dl>` | 0 |
| `bash scripts/t1640_control.sh <dl> <scratch>/control.log <python>` | 0 |
| `PYTHONHASHSEED=0 python -B -s scripts/t1640.py score <dl>` | 0 |
| `PYTHONHASHSEED=0 python -B -s scripts/t1640_posthoc.py <dl>` | 0 |
| `bash scripts/t1640_repeat.sh <dl> <scratch>/repeat <python>` | 0 |

The first `pairs` run also used seed 0. The repeat remakes `pairs`, `control`, `score` and `posthoc` under
`PYTHONHASHSEED=4`, and `score` under 1, 2 and 3. Every `.json` and `.md` output is byte-identical to the
committed one (`cmp` exit 0). No value depends on set order.
