# T1420 plan: recount of T203

Written before any count. Read so far: the issue, the T203 section of results/t201_205.md,
T203's task row, finding F205, and the raw format of ZL3b-n.txt (header lines and locus tags).
t201_205.py, its imports and T203's logs stay closed until the counts are pushed.

## Parse

1. File: dl/ivtff/ZL3b-n.txt. Record its sha256.
2. Locus lines start with `<page.n,XY>`. The type letter is the first letter of Y.
   Labels are L loci, paragraph text is P loci. C and R loci are skipped.
3. Markup, in this order: drop `<!...>` comments; `<->`, `<~>`, `<%>`, `<$>` and any other tag
   become a word break; `[a:b]` takes the first reading; `{...}` keeps its letters and loses the
   braces; `'` is dropped; `@NNN;` becomes one placeholder sign.
4. Words split on `.` and `,`.
5. A word is kept only if every sign is a lowercase EVA letter. Words with `?` or a rare-sign
   code are dropped. An empty word is dropped.
6. Second reader, run beside the first: the same, but letters inside `{...}` are deleted
   (the loader before T796).

## Counts

- Label types: distinct words on L loci. Text types: distinct words on P loci.
- o- types: types that start with `o` and are at least two letters long.
- Known after dropping o: the remainder is a member of the P-locus types.
- Glyph length: of the whole o- type, counting `cth ckh cph cfh ch sh` as one glyph each and
  every other letter as one.
- Length bins: one bin per exact glyph length. A label whose length has no text o- type is
  left out of both sides.
- Pool: label o- types and text o- types as separate items. A type in both sets appears twice.
- Text share, length-matched: per-bin text share, weighted by the label count in the bin.
- Difference: label share minus length-matched text share.
- Permutation: shuffle the known flags inside each bin, keeping each bin's label and text
  sizes. 2,000 draws, p = (1 + hits) / 2001, hit = draw difference >= observed (one-sided).
  Type lists are sorted before shuffling, with random.Random(1420).
- Call: prefix-like if the difference is at least +10 points and p < 0.01. Otherwise refuted.

## Targets and tolerances

| Row | T203 value | Tolerance | Decides |
|---|---|---|---|
| label o- types | 380 | exact | yes |
| known after dropping o, labels | 43.7% | exact to the printed digit | yes |
| known after dropping o, text length-matched | 47.8% | exact to the printed digit | yes |
| difference | -4.1 points | exact to the printed digit | yes |
| p (report table) | 0.9240 | draw rule below | yes |
| p (F205) | 0.92 | draw rule below | yes |
| call | refuted | same call | yes |

Draw rule: |p_own - p_T| <= 4 * sqrt(SE_T^2 + SE_own^2) + half the last printed digit of p_T.
SE_own = sqrt(p(1-p)/n_own). SE_T = SE_own * sqrt(n_own / n_T), with n_T = 2000 until T203's
code shows another count. If either p is 0, 1 or 1/(n+1), both SEs use the pooled
pbar = (hits_T + hits_own + 1) / (n_T + n_own + 2).

F205's "about half the time" for o- words inside the text is read as the 47.8% row.
The Latin control values (+43.0%, p 0.0005, +0.2%, p 0.40, the 500 and 181 type counts) are out
of scope and taken as printed.

## Decision

- supported: every deciding row matches and the call follows.
- refuted: a deciding row fails under the reviewed code's convention, with a concrete case.
- undecided: a check cannot run.

After the counts are pushed, T203's code is read. Each step this plan left open goes in
unstated.csv, and the verdict is judged under the code's convention. If the logged values
reproduce only with the old brace loader, they are judged under it and the current loader's
values are reported beside them.

## Run

python3.14 -I -B, standard library, one process, nice -n 10, on the Mac mini
(the issue names a Windows laptop with Python 3.10; the coordinator moved it here).
Output is run twice and compared with cmp.
