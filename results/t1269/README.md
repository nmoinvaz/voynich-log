## T1269: recount of T409 (closing glyphs in labels)

**Verdict: supported.** Under the reviewed code's conventions, all 27 deciding checks pass,
with or without the rounding allowance.

| | Label words | Labels closing | Matched text | 99% interval | o-first, labels / matched |
|---|---:|---:|---:|---|---|
| ZL, T409 | 1,072 | .924 | .940 | .921-.957 | .57 / .35 |
| ZL, recount | 1,072 | .9235 | .9401 | .9207-.9580 | .567 / .347 |
| IT2a, T409 | 945 | .924 | .943 | .923-.962 | .55 / .31 |
| IT2a, recount | 945 | .9238 | .9433 | .9238-.9630 | .550 / .306 |

### The call depends on a filter t409.md and F433 do not state

T409 drops words of one glyph. Only its script's docstring says so.
My plan's reading kept them, and its answer is `less` in both transcriptions.

| Plan's reading | Label words | Labels closing | Matched text | 99% interval | Answer |
|---|---:|---:|---:|---|---|
| ZL | 1,178 | .881 | .926 | .907-.946 | less |
| IT2a | 1,023 | .887 | .939 | .919-.956 | less |

Reverting only that filter also gives `less` in both (.888 and .887).
It removes 86 ZL and 78 IT2a label words, of which 38 and 34 close.
Most sit on f66r, f49v and f76r.

"Labels close like running text" therefore holds for label words of two or more glyphs.

### Unstated steps

Effect is what changes when that step alone goes back to the plan's reading.
The last column counts the deciding checks that then fail. `unstated.csv` has the full numbers.

| Step | T409's code | Plan | Effect if reverted | Fails |
|---|---|---|---|---:|
| Word length | 2+ glyphs | any | ZL 1,158, IT2a 1,023 words; both `less` | 18 |
| `@nnn;` codes | word dropped | kept | ZL 1,077 words | 4 |
| Apostrophes, capitals | word dropped | mark removed | ZL 1,077 words | 2 |
| `fRos` page header | none read | `$I=C`, `$L=B` | ZL matched .942, answer unchanged | 2 |
| Positions `/` and `!` | locus skipped | counted | ZL 1,073 words, `fRos` 146 | 2 |
| `<~>` | joins words | breaks | none | 0 |
| Small type, no `$L` | text without `$L` | all text | none | 0 |
| Per-closer, first-glyph matched shares | 20 draws per label word | 2000 draws | none on values shown | 0 |

The plan and the code agree on: comma and `<->` break words, `?` words are dropped,
`[a:b]` takes the first reading, braces are removed, draws are with replacement,
and the interval ends are sorted draws 10 and 1989.

### The fRos header bug

`scripts/anomaly_map.py:16` matches only `f<number><r|v>` page names, so `fRos` gets no `$I` or `$L`.
T409 then drew those 145 ZL label words from `fRos`'s own text, not from type C.
IT2a has no `fRos` labels.

It does not change the call. `exact.csv` gives the exact chance that matched text closes
as rarely as the labels do. `less` needs under .005.

| Reading | ZL | IT2a |
|---|---:|---:|
| T409's code | .0162 | .0077 |
| T409's code, header fixed | .0074 | .0077 |
| Plan | <.000001 | <.000001 |

With the header fixed, ZL's label share sits at the lower edge of the drawn interval.
`exact.csv` is an addition to the plan and decides nothing.

### Checks

`checks.csv` has 77 rows.

| Group | Pass | Pass without rounding allowance |
|---|---:|---:|
| Deciding | 27 of 27 | 27 of 27 |
| Other | 50 of 50 | 45 of 50 |

For per-closer and first-glyph matched shares, the standard error is that of a 20-draw share,
following the code. The plan had set the 2000-draw error. No deciding row depends on this:
each matched -n and o share is within the rounding allowance alone.

### Order of work

1. `plan.md` pushed (3d4421f5), then the counts (58c71851). No T409 script or log had been opened.
2. I then read `scripts/t409_label_closers.py`, `headers` in `scripts/anomaly_map.py` and the T409 logs.
3. The first check run failed two rows: ZL 1,073 words against 1,072, and `fRos` 146 against 145.
4. To find the word, I ran T409's `words()` beside mine from a scratch script.
   It was `ZL3b-n.txt:5388`, `<fRos.110,/L0>`, which `scripts/t409_label_closers.py:17` skips.
   I added that step to `t1269_check.py`.

I have no recollection of T409's code from an earlier task.

### Run

Mac mini, not the surface-laptop-4 the issue names. Python 3.14.10, `nice -n 10`, from the worktree root.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1269_count.py ~/Source/voynich-log/dl results/t1269` | 0 |
| `python3.14 -I -B scripts/t1269_check.py ~/Source/voynich-log/dl results/t1269` | 0 |

Both ran again into a scratch folder. All six CSVs and the check's output (`check.log`) compare
identical with `cmp`.

The scripts read `dl/ivtff`. T409 read `voynich_20261028/data`, which is not in this checkout.

One slip on my side: I removed three of my own scratch CSVs with `rm` instead of moving them
to the Trash. No repository or data file was touched.

### Text slips in T409's files

1. `results/t409/t409.md:3`: omits that words of one glyph, or with anything outside `a-z`, are dropped.
   Only `scripts/t409_label_closers.py:4-5` says so.
2. `results/t409/t409.md:3`: "Matched by illustration type" is not true of the `fRos` labels
   (`scripts/anomaly_map.py:16`).
3. `results/t409/t409.md:3`: "2000 draws" covers the closer share and interval only.
   The per-closer and first-glyph matched shares use 20 draws per label word
   (`scripts/t409_label_closers.py:56` and `:60`).
4. `scripts/t409_label_closers.py:4`: "words of label loci" leaves out that `:17` skips `/` and `!` loci.
