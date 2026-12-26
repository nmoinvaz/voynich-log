# T1815: does the blind read hold on other ciphers from the same generator? (issue #1423)

A build task. No manuscript text was decoded, no sealed benchmark target and no benchmark cipher was run.
The plan (`plan.md`) was committed and pushed before any value it judges was computed.

## Verdict: supported

`gibbs_t1801` at round 2's schedule read all six new development ciphers. Each result, the highest joint of 24 blind restarts,
recovers .899 to .913 of the letters, against .908 on the tune cipher (T580 B seed 900, F1889).
The rule asked for at least 5 of 6 at .80.

One caveat decides how firmly this reads: the freshness bar was set after its values were seen (see "What the plan got wrong").
Under T1806's stricter 1% bar, two ciphers fail the gate, n drops to 4, and the rule's verdict would be undecided, not supported.
Those two ciphers read as well as the other four.

## Deciding values against the bars

| Check | Value | Bar | Result |
|---|---:|---:|:-:|
| Control 1: generation reproduces seed 900 (lines and unit records) | byte-identical | byte-identical | pass |
| Control 2: tune cipher, 24 blind restarts, result's letters recovered | .9070 | >= .80 | pass |
| Control 2: round 2's 12 joints reproduced (reported only) | largest relative difference 0 | not a bar | reproduced |
| Control 3: tune cipher with shuffled words, result's letters recovered | .0808 | < .30 | pass |
| Control 4: reported joint against independent joint, every kept state (largest relative) | 3.3e-14, letters equal | <= 1e-6 | pass |
| Soundness: reader recovery of each cipher (lowest) | .9902 (903) | >= .985 | pass, 6 of 6 |
| Soundness: shared spellings, changed edges, words over the cap | 0, 0, 0 on every cipher | 0 | pass |
| Freshness: share of a window's 40-letter windows in the letter model's text (highest) | .0160 (906) | < .02 | pass, 6 of 6 |
| Cipher 901: result's letters recovered | .8987 | >= .80 | read |
| Cipher 902: result's letters recovered | .9134 | >= .80 | read |
| Cipher 903: result's letters recovered | .9018 | >= .80 | read |
| Cipher 904: result's letters recovered | .9024 | >= .80 | read |
| Cipher 905: result's letters recovered | .9010 | >= .80 | read |
| Cipher 906: result's letters recovered | .9060 | >= .80 | read |
| Ciphers read, of n = 6 sound | 6 | >= 5 supported, <= 2 refuted | supported |
| Second run, all `*.json`, `*.jsonl` and `states/*.txt` except `timing.jsonl` (18 files) | byte-identical | byte-identical | pass |
| Problem files across `PYTHONHASHSEED` 0 to 4, six ciphers, tune cipher and shuffled cipher | one hash each, no spread | identical | pass |

## Per cipher

Restart shares are of 24 restarts. "Read at .5" counts restarts with at least .5 of the letters recovered.
No restart landed between .23 and .89, so the same count holds for any bar from .23 to .89.
Every kept result is a restart that reads: there is no search miss and no selection miss.

| Cipher | Window start (letter) | First verse | Last verse reached | Kept restart (seed, restart) | Letters recovered | Split match | Kept joint | Restarts read at .5 | Share |
|---:|---:|---|---|---|---:|---:|---:|---:|---:|
| 901 | 200,002 | Exodus 26:2 | Leviticus 6:29 | 5, 2 | .8987 | .9525 | -163,180.5 | 6 | .250 |
| 902 | 630,008 | Judges 11:5 | 1 Samuel 5:5 | 5, 1 | .9134 | .9562 | -164,861.7 | 13 | .542 |
| 903 | 1,060,001 | 1 Chronicles 16:8 | 2 Chronicles 9:4 | 5, 3 | .9018 | .9509 | -158,940.6 | 9 | .375 |
| 904 | 1,490,001 | Psalm 118:86 | Proverbs 18:3 | 6, 1 | .9024 | .9515 | -163,293.4 | 7 | .292 |
| 905 | 1,920,000 | Ezekiel 9:6 | Ezekiel 27:34 | 4, 1 | .9010 | .9479 | -163,667.2 | 12 | .500 |
| 906 | 2,350,000 | Luke 3:1 | Luke 17:24 | 8, 1 | .9060 | .9522 | -161,136.0 | 12 | .500 |

Pooled, 59 of 144 restarts read (.41). The tune cipher read in 8 of 24 restarts in control 2 (.33).
The windows are letters of the whole Latin Bible (2,865,356 letters, as `cipher_letters` cuts them).
None touches T1806's targets, T535, T580 B seed 900 or T1801's development text.
Per-restart letters recovered, split match, joint and CPU seconds are in `restarts.md`.

![letters recovered against joint, per cipher](t1815.svg)

## Cost

CPU seconds per blind restart, from the binary's own rusage, on a machine at load of about 20 and 4 workers at `nice -n 10`.

| Run | Restarts | CPU s, lowest | CPU s, mean | CPU s, highest | CPU s, total |
|---|---:|---:|---:|---:|---:|
| Control 2 | 24 | 304.7 | 362.2 | 409.2 | 8,693 |
| Control 3 | 12 | 290.5 | 320.9 | 356.1 | 3,850 |
| Cipher 901 | 24 | 317.7 | 362.9 | 419.7 | 8,709 |
| Cipher 902 | 24 | 261.7 | 343.2 | 406.4 | 8,237 |
| Cipher 903 | 24 | 275.6 | 313.8 | 354.8 | 7,530 |
| Cipher 904 | 24 | 287.0 | 321.7 | 368.8 | 7,721 |
| Cipher 905 | 24 | 308.1 | 358.0 | 405.5 | 8,593 |
| Cipher 906 | 24 | 297.4 | 362.3 | 419.5 | 8,696 |

The six scored ciphers' summed wall seconds over 4 workers come to 4.1 h, the issue's estimate. The whole run is 17.2 CPU hours.

## What the plan got wrong

* **Freshness bar.** T1806 gates a cipher on 1% of its windows found in the letter model's text. This plan's head of the Bible is too short
  for six disjoint windows, so the windows come from the tail and the model's text is the tail without them. The shares were
  .0036, .0001, .0102, .0022, .0072 and .0160. The plan set its bar at .02 after seeing them.
  * Reading A (the plan's bar, .02): n = 6, 6 read, supported.
  * Reading B (T1806's bar, .01): ciphers 903 and 906 fail, n = 4, which the rule calls undecided.
  
  Both ciphers read at .902 and .906, in line with the four that pass (.899 to .913), so the parallel passages in Chronicles and Luke
  did not lift their scores. The plan's bar stands as written. A reader who holds T1806's 1% should take undecided with 4 of 4 read.
* **Per-restart rate.** The plan took 1 restart in 12 from round 2's blind run and gave 24 restarts a 12% chance of missing a read.
  Control 2's 24 restarts include round 2's 12 (reproduced exactly) and 12 new ones. The tune cipher read once in the first 12 and
  7 times in the new 12 (8 of 24, .33). The new ciphers read in .25 to .54 of restarts. Reading A: round 2's 1 of 12 was a low draw.
  Reading B: the rate is near .3 to .4 and the decipherer needs a handful of restarts, not dozens, to find the key on this generator.
  The decision is the same under both. Neither reading is tested here.
* **CPU per restart.** The plan quoted about 190 s from round 2. Restarts cost 260 to 420 s CPU on this machine at its load.
  Wall time still matched the issue's 4 h.
* **Control 2's bar.** The plan chose .80 because floating point could move which restarts read. The restarts reproduced exactly on this
  platform, so the looser bar was not needed. It was kept as written.

## Limits

* The six ciphers share the T580 tables and the Latin Bible's style. A read here says nothing about other tables or languages.
* They share the tune cipher's generator, so a pass means the schedule is not tuned to seed 900's draws. It does not mean the manuscript reads.
* The result is chosen by joint, which needs no truth. All six kept results read, so the selection rule held on every cipher.

## Commands

All run from the repository root with `T1815_SCRATCH` naming a scratch folder. Exit codes are in `log/exits.txt` and `log/`.

| Command | Exit |
|---|---:|
| `scripts/t1815_run.sh control1` | 0 |
| `scripts/t1815_run.sh control2` | 0 |
| `scripts/t1815_run.sh control3` | 0 |
| `scripts/t1815_run.sh gen` | 0 |
| `scripts/t1815_run.sh score` | 0 |
| `scripts/t1815_run.sh hashseeds` | 0 |
| `scripts/t1815_run.sh summary` | 0 |
| `scripts/t1815_run.sh repeat <scratch>/rep` (all seven phases again, then a byte comparison of 18 files) | 0 |
| `python3.14 -B -s scripts/t1815_graph.py` | 0 |
| `python3.14 -B -s scripts/t1815_tables.py` | 0 |

Each phase runs `PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1815_run.py` with 4 workers, after
`CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release` for `gibbs_t1801` (sha256 `d1babe2666d97f6e0f478bfd9026c5793306c02f0c295547fb581d91178654f2`).
The hash-seed check hashes each problem file under `env PYTHONHASHSEED=K python3.14 -B -s` for K = 0 to 4.
`T459`'s hard-coded manuscript header path is replaced at run time inside `t1815_run.py`; no older script was edited.

## Files

```
plan.md  README.md  t1815.svg  restarts.md
gen.jsonl      window, soundness, freshness and file hashes per cipher
control1.json  control2.json  control2.jsonl  control3.json  control3.jsonl
scored.jsonl   one row per restart (144)
summary.json   per-cipher outcome and the verdict inputs
joints.json    control 4, the independent joint of every kept state
hashseeds.json problem-file hashes for PYTHONHASHSEED 0 to 4
states/        kept state of each result
timing.jsonl   CPU and wall seconds per restart
log/           stdout and stderr of each phase, exit codes
```

Cipher text and plaintext stay out of the repository; `gen.jsonl` holds their sha256.
