# T851 · Only one ligature mark can move between pages

[Issue 454](https://github.com/nmoinvaz/voynich-log/issues/454) · [Plan](plan.md) ·
[Reproduction](reproduction.csv) · [Coverage](coverage.csv) · [Gate](gate.csv)

**Untestable.** Only one marked token can change pages under the
registered exchange. The test counts pairs of marked mobile tokens,
so no assignment can generate a pair. No observed page mark totals
were computed. This leaves the question of page concentration open.

| Exact word × hand × section | Strata | Readable tokens | Marked tokens |
|---|---:|---:|---:|
| Occurs on a single page | 8,632 | 9,160 | 230 |
| Multiple pages, all flags equal | 3,049 | 25,551 | 40 |
| Multiple pages, both flag values | 1 | 26 | 1 |
| Total | 11,682 | 34,737 | 271 |

Use T167's original raw P word reader, including the letters inside
braces. The [mobile inventory](strata.csv) preserves token locations
and the stratum total, without identifying the marked occurrence.
Single-page strata are excluded first. Constant multipage strata offer
no choice of which tokens bear a mark. A separate sorted grouping of
the same T167 records confirmed the counts and the impossibility of a
pair without computing observed page totals.

## Control stop

The reproduction at `e50e31f2` matched every published T167 hand and
section denominator and mark rate to the displayed precision.
The [toy](toy.csv) exhausts overlapping strata, checks pair counts
against direct enumeration and rejects an intentional margin error.

| Synthetic arm | Calls | Requirement |
|---|---:|---:|
| Uniform | 0/100 | At most 10 |
| Favored pages | 0/100 | At least 80 |

The plant favors a randomly chosen fifth of eligible pages within hand
and section, rounded up. Tokens there get eight times the sampling weight.
The fixed mark total still permits only one mark. Every [synthetic
trial](trials.csv) and its 999 null assignments had zero pairs, giving
upper-tail p = 1 with ties. The gate stopped as required. The analysis
cannot distinguish properties of the manuscript from transcription practice.

## Reproduction

From the worktree root with the project dependencies installed, run

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t851_check.py "$REPO" "$DATA/bible" scripts "$DATA"
nice -n 10 python3 -I -B scripts/t851_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

All tables replayed byte for byte. The gate exits nonzero with
`ValueError: untestable` after verifying them. Omit `--verify` to
regenerate. Replace it with `--mutate=margin` for the deliberate failure.
