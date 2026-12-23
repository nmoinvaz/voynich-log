# T1540 · Recount of the T663 controls

**Supported.** All 480 deciding rows match. 471 are identical to the last printed digit. The other
nine are the planted page intervals' clearances, which use a different bootstrap generator and stay
within tolerance. T663's call follows: the registered shuffle check fails, so the comparison is not
scored. Observed D was not computed.

| Check | T663 | Recount |
|---|---:|---:|
| Texts passing the shuffle check, of 27 | 1 (H12) | 1 (H12) |
| Planted shortenings found, of 180 | 180 | 180 |
| Texts with exact null SD above .02 | 20 | 20 |
| Smallest planted decrease | .28428 | .28428 |

| Text | Lines | Null SD | Shuffles inside, of 20 |
|---|---:|---:|---:|
| ZL3b A | 829 | .03625 | 6 |
| ZL3b B | 1,432 | .02697 | 9 |
| H12 | 7,299 | .01333 | 18 |

The exclusion counts, sample sizes, word SDs, exact null SDs, shuffle extremes, pass counts and
plant counts all reproduce. [Plan](plan.md) · [All rows](checks.csv) · [Unstated steps](unstated.csv)

## First pass

The [blind pass](blind.json) failed 193 deciding rows, all in counts and values that follow from the
counts. No pass count or gate failed, and the call was the same. Under the reviewed code's
conventions every row matches. One blind miss was a stated rule: the e-NDP dummy blocks.

The steps that move rows are how words are split, what counts as a physical line, what counts as end
punctuation, how Berlin and Vienna marks apply, and three Voynich choices (rosettes page, `@`
locators, unreadable last word before an opener).

## Exploratory, after the results

[2,000 shuffles per text](shuffles2000.json) give empirical SDs within .965 to 1.04 of the exact
null SD. Under a normal model, H12 passes 18 of 20 with probability .49. H1 (.61), H7 (.42) and H13
(.40) are close to it. The expected number of texts passing is 2.1. Which single text passed is
chance. The stop does not depend on it, since B2 alone reaches 18 with probability near zero.

The logged values need brace letters kept, which the reader T663 used already does. Deleting them
fails 22 deciding rows.

## Text slips

- `results/t641/plan.md` lines 33-34 say to split at white space and punctuation and to keep
  abbreviation signs as letters. The code splits at every non-letter, including private-use
  abbreviation signs. F1 gains 788 tokens this way (1.84% of its tokens), mostly at U+F158. H1
  gains 434. T663 measures word lengths with these tokens.
- `results/t641/plan.md` line 38 says "terminal punctuation". The code accepts any Unicode
  punctuation mark, a comma or hyphen included.
- `results/t663/plan.md` lines 11-12 split paragraphs at marked starts, ends and page changes. The
  code also splits at `@` paragraph locators, and leaves out the rosettes page without saying so.

## What ran

From the worktree root, Python 3 standard library only, one process at `nice -n 10`. No set or dict
order reaches a value, so hash seeds were not varied.

| Command | Exit |
|---|---:|
| `python3 -I -B scripts/t1540_recount.py . ~/Source/voynich-log/dl results/t1540/recount.json` | 0 |
| `python3 -I -B scripts/t1540_check.py . results/t1540/recount.json results/t1540/checks.csv` | 0 |
| `python3 -I -B scripts/t1540_recount.py . ~/Source/voynich-log/dl results/t1540/shuffles2000.json --extra 2000` | 0 |

Each was run twice and the outputs compared with `cmp`, with no difference. `--blind STEP` redoes
one unstated step the first-pass way, and `--braces delete` drops brace letters. `blind.json` comes
from the script as first committed.

## Read beyond the issue's list

Before the counts: `results/t442` (the GC table and its source notes), the T659 and T632 plans, the
T659 tables, a few other task rows and F451, the one-line docstrings of the t663, t652 and t641
scripts, and tag tallies of the input files. No t663, t652 or t641 script or import was read past
that line or run until the blind pass was pushed. None was run at any time.
