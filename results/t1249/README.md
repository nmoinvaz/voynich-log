# T1249 · Replay of T882

**Supported.** T882's script reproduces its results. The four CSV files are byte-identical and all
56 compared numbers match. The script stops at the same power check: IT2a recovers the planted effect
in 157 of 200 trials, below the bar of 160. T882's untestable result stands.

## Commands

Run from the worktree root as [plan.md](plan.md) lists them, at `nice -n 10`, one at a time.

| Command | Exit | Expected | Log |
|---|---:|---:|---|
| `t882_gate.py ... --verify`, unchanged | 2 | 2 | [verify.log](replay/verify.log) |
| `t1249_t882_gate.py ...`, writes the replay | 2 | 2 | [replay.log](replay/replay.log) |
| `t882_gate.py ... --verify --mutate=slot` | 1 | 1 | [mutate.log](replay/mutate.log) |
| `t1249_compare.py` | 0 | 0 | [compare.csv](compare.csv) |
| `cmp` on `coverage`, `gate`, `margins`, `trials` | 0 each | 0 | |

Each script run took under 1 s. Exit 2 is the power stop. Exit 1 is the broken fixture failing at
"second slot and bench".

## Changed copies

- `scripts/t1249_t882_gate.py`: one line changed, so output goes to `results/t1249/replay`.
- `scripts/t1249_compare.py`: compares only.

No replayed file is over 100 kB, so all are committed and there is no `texts.sha256`.
No script calls the solver or computes drift.

## Compared numbers

| Number | Source | T882 | Replay | Same |
|---|---|---:|---:|---|
| coverage.csv SHA-256 | results/t882/coverage.csv | 175346dd1c8bdce4 | 175346dd1c8bdce4 | yes |
| gate.csv SHA-256 | results/t882/gate.csv | 23d14756a3b80622 | 23d14756a3b80622 | yes |
| margins.csv SHA-256 | results/t882/margins.csv | c109c151a31b218c | c109c151a31b218c | yes |
| trials.csv SHA-256 | results/t882/trials.csv | 519fe19abcd28ce2 | 519fe19abcd28ce2 | yes |
| ZL3b odds 1 calls, trials.csv against gate.csv | results/t882/gate.csv | 8 | 8 | yes |
| ZL3b odds 2 calls, trials.csv against gate.csv | results/t882/gate.csv | 187 | 187 | yes |
| IT2a odds 1 calls, trials.csv against gate.csv | results/t882/gate.csv | 14 | 14 | yes |
| IT2a odds 2 calls, trials.csv against gate.csv | results/t882/gate.csv | 157 | 157 | yes |
| ZL3b X cutoff | results/t882/README.md:16 | 73 | 73 | yes |
| ZL3b null calls | results/t882/README.md:16 | 8 | 8 | yes |
| ZL3b exact false-call rate | results/t882/README.md:16 | .034923 | .034923 | yes |
| ZL3b plant calls | results/t882/README.md:16 | 187 | 187 | yes |
| ZL3b exact power | results/t882/README.md:16 | .959463 | .959463 | yes |
| IT2a X cutoff | results/t882/README.md:17 | 31 | 31 | yes |
| IT2a null calls | results/t882/README.md:17 | 14 | 14 | yes |
| IT2a exact false-call rate | results/t882/README.md:17 | .049619 | .049619 | yes |
| IT2a plant calls | results/t882/README.md:17 | 157 | 157 | yes |
| IT2a exact power | results/t882/README.md:17 | .826619 | .826619 | yes |
| ZL3b fewer than seven words | results/t882/README.md:31 | 1047 | 1047 | yes |
| IT2a fewer than seven words | results/t882/README.md:31 | 1068 | 1068 | yes |
| ZL3b any unreadable word | results/t882/README.md:32 | 220 | 220 | yes |
| IT2a any unreadable word | results/t882/README.md:32 | 56 | 56 | yes |
| ZL3b second word longer than two glyphs | results/t882/README.md:33 | 2365 | 2365 | yes |
| IT2a second word longer than two glyphs | results/t882/README.md:33 | 2564 | 2564 | yes |
| ZL3b no other short interior word | results/t882/README.md:34 | 157 | 157 | yes |
| IT2a no other short interior word | results/t882/README.md:34 | 162 | 162 | yes |
| ZL3b kept lines | results/t882/README.md:35 | 235 | 235 | yes |
| IT2a kept lines | results/t882/README.md:35 | 173 | 173 | yes |
| ZL3b kept lines with both lengths | results/t882/README.md:36 | 114 | 114 | yes |
| IT2a kept lines with both lengths | results/t882/README.md:36 | 59 | 59 | yes |
| ZL3b single-glyph slots among all kept interiors | results/t882/README.md:37 | 172 | 172 | yes |
| IT2a single-glyph slots among all kept interiors | results/t882/README.md:37 | 68 | 68 | yes |
| ZL3b margin rows against coverage kept | results/t882/coverage.csv | 235 | 235 | yes |
| ZL3b frozen margin hash | results/t882/plan.md:24 | 6a8316f2a57a5a2b… | 6a8316f2a57a5a2b… | yes |
| IT2a margin rows against coverage kept | results/t882/coverage.csv | 173 | 173 | yes |
| IT2a frozen margin hash | results/t882/plan.md:25 | 7051828c56850926… | 7051828c56850926… | yes |
| F965 IT2a plant calls | findings.csv:966 | 157 | 157 | yes |
| F965 IT2a plant trials | findings.csv:966 | 200 | 200 | yes |
| F965 IT2a shortfall | findings.csv:966 | three | three | yes |
| F965 bar | findings.csv:966 | 160 | 160 | yes |
| F965 IT2a exact power | findings.csv:966 | .83 | .83 | yes |
| F965 ZL plant calls | findings.csv:966 | 187 | 187 | yes |
| F965 ZL exact power | findings.csv:966 | .96 | .96 | yes |
| F965 ZL lines | findings.csv:966 | 235 | 235 | yes |
| F965 ZL one-glyph slots | findings.csv:966 | 172 | 172 | yes |
| F965 IT2a lines | findings.csv:966 | 173 | 173 | yes |
| F965 IT2a one-glyph slots | findings.csv:966 | 68 | 68 | yes |
| F965 ZL null calls | findings.csv:966 | 8 | 8 | yes |
| F965 IT2a null calls | findings.csv:966 | 14 | 14 | yes |
| F965 null trials | findings.csv:966 | 200 | 200 | yes |
| T882 row ZL lines | tasks.csv:883 | 235 | 235 | yes |
| T882 row ZL slots | tasks.csv:883 | 172 | 172 | yes |
| T882 row ZL power | tasks.csv:883 | .959 | .959 | yes |
| T882 row IT2a lines | tasks.csv:883 | 173 | 173 | yes |
| T882 row IT2a slots | tasks.csv:883 | 68 | 68 | yes |
| T882 row IT2a power | tasks.csv:883 | .827 | .827 | yes |
