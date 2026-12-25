# T1806 · Sealed blind-decode benchmark with transcription noise

[Issue 1414](https://github.com/nmoinvaz/voynich-log/issues/1414) · [Plan](plan.md) · [Swap control](control.jsonl) ·
[Checks 1 and 2](checks.csv) · [Check 3](states.csv) · [Check 4](hashes.csv) · [Sealed hashes](sealed.csv) ·
[Generation](gen.jsonl) · [Noise](noise.json)

**Built. All four checks passed.** A build task: no decoder was run and the manuscript was not decoded.

## Checks

| Check | Value | Bar | Result |
|---|---:|---:|---|
| Swap control: stored Latin Bible and Pliny ciphers rebuilt byte for byte | 2 of 2 | 2 of 2 | passed |
| 1. True plaintext on the 5 clean ciphers, letters and word split | 1.0 and 1.0 on all 5 | 1.0 | passed |
| 2. Random letters on the true splits, 5 ciphers x 5 seeds, largest \|z\| from chance | 2.39 | 4 | passed |
| 3. Stored T844 states rescored, largest difference from saved `acc` | 0.0 on 4 of 4 | 1e-9 | passed |
| 4. Two builds, identical cipher and noisy files | 10 of 10 | 10 of 10 | passed |

Check 1 also scores 1.0 on the 5 noisy targets. The two wrong guesses score below 1.0: the plaintext shifted one letter
reads .027 to .032, and every word as one unit reads .263 to .353 with word split .436 to .526.
Check 3's `split_match` also agrees exactly. Checks 1 to 3 gave identical files under `PYTHONHASHSEED` 0 to 4.

## Chance levels

| Cipher | Expected letters, true splits | Observed, 5 seeds | Observed, every word one unit |
|---|---:|---:|---:|
| fresh1 | .0753 | .0739 to .0768 | .0259 to .0280 |
| fresh2 | .0744 | .0733 to .0759 | .0243 to .0268 |
| fresh3 | .0750 | .0736 to .0777 | .0257 to .0270 |
| t535 | .0768 | .0755 to .0795 | .0195 to .0204 |
| pliny | .0751 | .0717 to .0763 | .0252 to .0268 |

## Ciphers

In `~/Source/voynich-log/dl/t1806_bench/`, never committed. `cipher/<name>.txt` and `cipher/<name>_noisy.txt` hold one
cipher line per file line, words separated by spaces. `sealed/` holds the truth.

| Name | Plaintext | Scribe seed | Lines | Words | Units | Noisy words | T580 reader recovery |
|---|---|---:|---:|---:|---:|---:|---:|
| fresh1 | Pliny NH 8-11 | 1806 | 2,616 | 23,000 | 34,337 | 22,823 | .9880 |
| fresh2 | Pliny NH 12-19 | 1807 | 2,560 | 23,000 | 34,293 | 22,830 | .9865 |
| fresh3 | Pliny NH 33-37 | 1808 | 2,613 | 23,000 | 34,348 | 22,780 | .9863 |
| t535 | Latin Bible (public) | 610 | 2,595 | 22,996 | 38,152 | 22,785 | |
| pliny | Pliny NH 20-27 (public) | 900 | 2,621 | 23,000 | 34,421 | 22,781 | |

The fresh ciphers are `make(.25, "B", .05, seed)` of T580 on the first 56,000 letters of the books named.
Their soundness bar is .985 recovery with no shared spelling, changed edge or word over the cap.
No 40-letter window of a fresh plaintext is in the Latin Bible or in the Pliny 20-27 text used before.

## Noise

Currier B word slots of the T1802 consensus: 23,452.

| Move | Count in the consensus | Rate per slot | Applied to the noisy copy |
|---|---:|---:|---|
| Space missing in some reading (`some`) | 219 | .0093 | space removed |
| Doubtful space | 1,676 | .0715 | space removed |
| One-reading inner break (`some` 331, `doubtful` 1,192) | 1,523 | .0649 | space added inside a word |

Every `some` and `doubtful` draw removes the space, so the noisy copy is the hardest reading.
T1802's own check 2 failed (99.049% against 99.6%); these counts carry whatever that means for the file.

## Using it

A decoder reads only `cipher/<target>.txt`, where a target is a name with or without `_noisy`.
It writes `<target>.guess.jsonl`: line i is a JSON array of `[glyphs, letter]` pairs for cipher line i.

* The glyph strings, joined, must equal the cipher line with its spaces removed. The cipher's spaces need not be kept.
* `letter` is one lower-case letter, or `""` for no reading. j counts as i, v as u.

```
python3.14 -B -s scripts/t1806_score.py ~/Source/voynich-log/dl/t1806_bench <target> <guess file>
```

It prints `acc` (letters, T587's scoring) and `split` (share of true words split right), over the clean cipher's words.

**The seal is a rule, not a lock.** The scripts are committed, so the fresh plaintexts can be rebuilt from them.
Whoever builds or tunes a decoder must not open `sealed/`, run `gen fresh*`, or put Pliny books 8-19 or 33-37 in a
language model. Scoring prints numbers only, but repeated scoring can tune to a target: report every scored guess.
All five ciphers share the T580/T535 tables.

## Commands

From the worktree root. `OUT` is `<scratch>`, `D` is `~/Source/voynich-log/dl/t1806_bench`. All ran at `nice -n 10`
with at most 2 processes.

| Command | Exit |
|---|---:|
| `scripts/t1806_run.sh control OUT` | 0 |
| `scripts/t1806_run.sh build OUT/build D` | 0 |
| `scripts/t1806_run.sh check OUT/check D` (seeds 0 to 4) | 0 |
| `scripts/t1806_run.sh build OUT/replay D/replay` | 0 |
| `scripts/t1806_run.sh replay OUT/check D` | 0 |

`D/replay` was moved to the Trash after the comparison. No graph: there is no decoder result to show.

## Limits

* Check 3's four state files are untracked files in the main checkout (`results/objective_forecast/states/`); their
  hashes are in [states.csv](states.csv). Files added there later were not scored.
* All truth units are single letters, so a one-letter guess per unit can reach 1.0.
