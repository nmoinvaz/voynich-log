# T1362: recount plan for T186 and T193 (issue #965)

Written before any count.

## Inputs read

The T186 section of `results/t184_192.md`, `results/t193_200.md` lines 1 to 14, the task rows of T186 and T193, findings F188 and F195, and the issue body. No script of the reviewed tasks was opened or run.

The data is `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.

## Parse (natural reading of unstated steps)

1. Take every locus of paragraph type (locus code with `P`). One locus is one line.
2. Remove `<!...>` comments. Treat `<->` and other drawing breaks as word breaks, and drop other `<...>` tags.
3. `[a:b]` takes the first reading. Drop `{` and `}`.
4. Split on `.`, `,` and spaces.
5. A glyph is one EVA character. A word counts only if it is all `a` to `z`. Position in the line is set before this filter.
6. Line-final is the last token of the line, including a one-word line. Mid-line is neither first nor last.

## Counts

- `-m words`: line-final words ending in `m`, counted by token. Stem is the word minus `m`. Empty stems are skipped.
- Endings: for each such token, every mid-line token that starts with the stem gives its rest, if the rest has 1 to 4 glyphs. A share is pooled: that ending's count over all rests tallied.
- Unmatched baseline: the same for line-final words not ending in `m`, with stem = word minus its last glyph.
- Matched (T193): group both sets of stems by the stem's last glyph. Per group, pooled `-iin` share for each set. Weighted difference = sum of n_g (share_m - share_other) / sum of n_g, with n_g the `-m` token count.

## Tolerance

Every value is an exact count or share. It must match exactly, to its last printed digit. No value depends on random draws.

## Deciding rows

| Row | Target |
|---|---|
| `-m` words | 625 |
| T186 `-iin`: `-m` share, baseline, difference | 25.7, 7.0, +18.7 |
| T186 `-r` | 16.6, 5.7, +10.9 |
| T186 `-l` | 13.8, 5.4, +8.4 |
| T186 `-in` | 11.0, 4.8, +6.2 |
| T186 `-ir` | 3.4, 0.9, +2.4 |
| T186 `-m` | 1.2, 0.4, +0.8 |
| T186 `-iiin` | 1.2, 0.3, +0.9 |
| T186 `-n` | 1.2, 8.0, -6.9 |
| T193 a: n, `-m` share, other share, difference | 496, 33.6, 36.1, -2.4 |
| T193 o | 92, 0.6, 0.6, +0.1 |
| T193 i | 29, 2.5, 0.6, +1.9 |
| T193 d, y, l | 2, 0.0, 0.0, +0.0 |
| T193 e | 1, 0.0, 0.0, +0.0 |
| T193 weighted difference | -1.8 |

Calls:

- T186: the top ending for `-m` stems is `-iin` and it beats the unmatched baseline by at least 15 points (passes).
- T193: the matched `-iin` difference is under 15 points (fails the bar).

## Decision rule

Supported if every deciding value matches and both calls follow. Refuted if one fails under the reviewed code's convention, with a concrete case. Undecided if a check cannot run.

Where the report or task row leaves a step unstated, the reviewed code's convention is read after the first pass is committed and pushed, listed in `unstated.csv`, and used to judge.
