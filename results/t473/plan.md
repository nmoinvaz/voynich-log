# T473 plan: variant and shared signs in the key (#89)

Fixed before any value it judges is computed. Where the issue and the task leave a step open, the choice is made here and marked **[chosen]**.

## Question

Does the Voynich read as a language once (Part 1) glyphs that may be free variants of one letter are merged, or (Part 2) up to 4 units may each stand for two letters, the letter chosen at each occurrence by the letter model in context? Measure only; no decoded text is claimed.

## Common pipeline (T423 rule at T538's settings, F772)

- Script `scripts/t423_halves_solve.py` logic reused by import (not edited): mdl segmenter only, `VOYNICH_ORDER=5`, 128 restarts x 1,000,000 moves, `VOYNICH_INIT_NOISE=0.001`, units seen 5+ times (`MINCOUNT`), letter model from the Bible per language (`tail` for solving, `head` for the control text), `VOYNICH_APPROX` unset.
- Loader: `scripts/t351_chunk_solve.layout_pages` (layouts A and B, built from ZL3b by the repo's `T.build`). ZL3b is read from the research checkout's `ZL3b-n.txt`; `cmp` shows it byte-identical to `dl/ivtff/ZL3b-n.txt`. The Naibbe ciphertext and tables, the Timm text and the Bibles come from the same inputs as T538.
- Voynich glyphs are the tuple glyphs of the layouts (`ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` single glyphs).
- Rule per configuration, copied from T423: a language is solvable if its control reads >= .60 of letters on layout B units; share = Voynich gain / control gain (gain = real order minus words shuffled in page, per-trigram score); candidate if a non-Arabic share >= .5 with a .2 lead over the next language in that layout; refuted if none and >= 8 controls are solvable; undecided if fewer than 8 solvable. Arabic is reported, not decided on.
- Solver commit: `git log -1 --format=%h -- solver` = `73d38a1cb` (carries the `VOYNICH_APPROX` switch and the T989 speedups; its history was rewritten, so `0edb968c1` is not an ancestor, but the code it added is present). Part 1 uses `solver/target/release/anneal`; Part 2 uses `solver_t473/target/release/anneal`, which must reproduce the base solver's output byte for byte on single-valued input (checked before use).
- Seeds: `random.Random(f"473-<phase>-<config>-<fields>")`; solver seed drawn from that stream. Nothing depends on set order; the hash-seed check below confirms it.

## Part 1: merges

Configurations (glyph map applied to every word before segmentation, in Voynich, controls and Naibbe alike; the first glyph of the pair is the survivor):

| Config | Map |
|---|---|
| kt | t -> k |
| lr | r -> l |
| chsh | sh -> ch |
| ao | o -> a |
| all4 | all four maps together |

F387 ranks k/t, l/r, ch/sh and a/o; the pairs are fixed by the issue.

**Control (i), pass bar >= .6** [chosen reading of "units"]: the merge acts on glyphs before the blind segmenter, so a unit here is a glyph. Naibbe (first 23,000 words, Bible-Latin model, 3 seeds, mdl segmenter) with the N most frequent glyphs each replaced at every occurrence by one of two new symbols at random (p = .5), then the matching merge undoes the split. N = 4 for `all4`, N = 1 for the singles. The N glyphs are the N most frequent in the Naibbe text (blind, by count). Pass: the median accuracy over 3 seeds >= .60, separately for N = 4 and N = 1. The identity of the merged text with the original makes this a check of the merge path and the segmenter on split-then-merged text, not of the Voynich pairs.

Diagnostics, no bar: (d1) the N = 4 split left unmerged; (d2) the real pairs of `all4` merged into unsplit Naibbe (the cost of a false merge); (d3) one single merge (kt) into unsplit Naibbe. Reported next to the T538 Naibbe medians (.903-.909).

**Gate**: a configuration runs the Voynich phases only if its matching control (i) passes (N = 4 for all4, N = 1 for the singles). If it fails the configuration is control-failed and its Voynich phase is not run.

**Voynich phases per configuration**: phases `control` (16 languages, layout B), `voynich` (each solvable language x layouts A, B). Timm's false-alarm phase (`timm`, first 10,832 words, layout N, merged by the same map) runs only for a configuration that is a candidate.

Order of configurations: all4, kt, lr, chsh, ao.

## Part 2: shared signs (solver_t473)

Mode in `solver_t473/` (a copy of `solver/`; `solver/` is not edited): the input gets an optional section `twovalue n bitrate k2rate {unit k2}[n]`, n <= 4. Each listed unit has a first letter `k[u]` (moved as any type) and a second letter `k2[u]`; each occurrence has a bit choosing which. Moves, inside the existing 1,000,000 per restart: a share `bitrate` = .20 flips one random occurrence's bit; a share `k2rate` = .01 changes one unit's second letter; the rest are the usual key moves, which for a two-valued unit shift its bit-0 occurrences. Score is unchanged (letter n-gram log-probability minus the letter-share term). Output adds the second letters and each unit's bits. Bits are annealed jointly with the key, so the letter at an occurrence is the one the letter model prefers in context.

**Blind choice of the 4 units [chosen]**: from a baseline single-valued solve of the same units (key K0), for each unit u with >= 50 tokens and each other letter c, let W_i(x) be the sum of the letter-model log-probabilities of the windows covering token i with letter x at i and K0 elsewhere. Wins(c) = tokens with W_i(c) > W_i(K0[u]). Keep (u, c) only if .2 <= |Wins(c)| / n_u <= .8. Score(u, c) = sum over Wins of (W_i(c) - W_i(K0[u])) / n_u. Each unit takes its best c; the 4 units with the highest scores (score > 0) are listed with that c as k2; fewer than 4 if fewer qualify. Truth is never used. The same selection runs on the shuffled-order text, so real and shuffled are treated alike.

**Control (ii)**, 3 seeds, Naibbe first 23,000 words with the true parse:

- Sharing [chosen]: rank (role, glyph string, letter) triples by count; walk down, pair each unused triple with the next unused triple of the same role whose letter differs from its own and from all letters already in a pair; stop at 4 pairs. This gives (P k = i, P ch = e), (U ol = a, U qokain = u), (U qokeey = s, U qokaiin = t), (U qokeedy = r, U daiin = n). The second member's string is rewritten to the first's everywhere, so each pair shares one unit: 3,082 of 34,720 unit tokens (8.9%) sit on the 4 shared units.
- Arms: (a) shared text, two-value mode with the blind choice; (b) shared text, standard solve; (c) unshared text, two-value mode (false-alarm diagnostic, no bar).
- Accuracy as in T423 (a letter counts only where the word's blind split matches the true one and the solved letter equals the plaintext, j=i, v=u). Reported overall and on shared-unit tokens (tokens whose unit is one of the 4 shared strings).
- Pass bar, literal part: (a) overall median >= .60.
- The coordinator's second clause, "below .6 without it" for (b) overall, cannot hold: the minority letters of the 4 pairs are 1,440 of 34,720 tokens (4.1%), so a single-valued reader loses at most that share, from about .9 to about .86. **[chosen]** The clause is judged on shared-unit tokens: (b) shared-token accuracy < .60 and (a) shared-token accuracy >= .60 and >= (b) + .15. (b) overall is reported against .60 and will be stated as not below it if it is not. The control passes only if the literal part and the shared-token clauses all hold. If the coordinator rules the literal clause binding, the control reads control-failed by that arithmetic, not by the solver; the README will give both readings.

**Gate**: Part 2's Voynich phases run only if control (ii) passes.

**Voynich phases**: per job (control language, or Voynich language x layout), for real and shuffled text: baseline solve, blind choice, two-value solve; gain = two-value real score minus two-value shuffled score; controls use the same two-value procedure on the language control's text. Same phases, rule and Timm condition as Part 1, on unmerged units.

## Verdict rule

Per configuration and per part the T423 rule above. Overall:

- **supported**: any configuration or Part 2 is a candidate and its Timm check shows no false alarm.
- **refuted**: every configuration of both parts that ran is refuted (>= 8 solvable controls), and each part had a passing control. Scope: only ciphers whose word splits the mdl segmenter finds (F666, F1881).
- **control-failed**: both parts failed their control.
- **mixed**: one part refuted and the other control-failed or undecided, or a candidate whose Timm check is a false alarm.
- **undecided**: otherwise.

Abstain (undecided) for a configuration with fewer than 8 solvable controls. Report the best share per configuration against T538's .099 (B, Polish) as the gradient; one graph.

## Checks

- Positive controls first; no Voynich phase before its gate passes.
- Rerun check: after scoring, the jobs of the gates and the first 4 jobs of each phase of `all4` and Part 2 are rerun in scratch; the rows must be byte-identical. A full rerun of every phase is not affordable (days). The hash-seed spread (`PYTHONHASHSEED` = 0..4) is run on the same subset and reported.
- No value or bar here is changed after a value is seen; a wrong plan step is reported with both readings.
- Compute: up to 4 worker processes at `nice -n 10`, one phase at a time, systemd-run units, `wait-arriba`.
