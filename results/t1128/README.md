# supported

T430 (F485) reproduces. `scripts/t430_stroke_junction.py`, unchanged, writes a report
byte-identical to `results/t430/t430.md`
(sha256 4b40098593e45c91b71e8d1a41afec5f78006c7c4242c978bcf3f9bc5b0c6265).
Full replay, no subset, no sed-patched copy or wrapper, one process.

## Compared numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Controls, class-led hits (pen / Stolfi) | 10/10 / 10/10 | 10/10 / 10/10 | yes |
| Controls, identity-led hits (pen / Stolfi) | 0/10 / 0/10 | 0/10 / 0/10 | yes |
| Controls, median S class-led (pen / Stolfi) | 1.00 / 1.00 | 1.00 / 1.00 | yes |
| Controls, median S identity-led (pen / Stolfi) | 0.10 / 0.26 | 0.10 / 0.26 | yes |
| In-line pairs (ZL / IT2a) | 29,183 / 28,868 | 29,183 / 28,868 | yes |
| Glyph excess MI, nats (ZL / IT2a) | 0.1384 / 0.1279 | 0.1384 / 0.1279 | yes |
| Pen S (ZL / IT2a) | .299 / .339 | .299 / .339 | yes |
| Pen random median (ZL / IT2a) | .068 / .063 | .068 / .063 | yes |
| Pen random 99.5th (ZL / IT2a) | .367 / .418 | .367 / .418 | yes |
| Pen p (ZL / IT2a) | .0290 / .0190 | .0290 / .0190 | yes |
| Stolfi S (ZL / IT2a) | .532 / .555 | .532 / .555 | yes |
| Stolfi random median (ZL / IT2a) | .271 / .274 | .271 / .274 | yes |
| Stolfi random 99.5th (ZL / IT2a) | .655 / .658 | .655 / .658 | yes |
| Stolfi p (ZL / IT2a) | .0400 / .0440 | .0400 / .0440 | yes |
| Best 3 end classes | y d / n r s m k t / l o e a | same | yes |
| Best 3 start classes | o ch sh y cth ckh cph e / q d l k s t r p f / a | same | yes |
| Verdict per partition | undecided / undecided | undecided / undecided | yes |

F485's rounded figures (30-34%, 6-7%, p .02-.03, 53-56%, 27%, p .04, S 1.00) agree with these.

`t430.log` also matches: the replayed stderr progress lines, stdout and exit status are the same.
The last three lines of `replay/t430.stderr` are the timer's, not the script's.

## Not replayed

The control rows of `t430_run1_control_bug.md` and `.log` (0/10 hits; median S 0.20, 0.11, 0.51,
0.26) came from an earlier version of the script that was never committed. F485 cites that run
only to say its control failed. Its Voynich and exploratory rows equal the replay's.

## Disagreements

None. The result file records no command line; the arguments follow the script's usage line.

## Commands

From the worktree root; the scratch work directory was outside the repository.

| Command | Exit |
|---|---:|
| `gtimeout 3600 nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t430_stroke_junction.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible <work> ~/Source/voynich-log/dl results/t1128/replay/t430.md` | 0 |
| `cmp results/t1128/replay/t430.md results/t430/t430.md` | 0 |

Run time 205 s wall, 87 s CPU, Python 3.14.7. Input hashes are in `plan.md`.
