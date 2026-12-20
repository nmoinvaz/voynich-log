# Rollover scheme · brute-force protocol (frozen 2026-12-17 before any Voynich run in this folder)

Hypothesis. Each plaintext letter is written as a base sign (remainder r) plus marks (rollover count q);
the letter's slot in the alphabet is q*m + r. Languages: Latin (23 slots a..z with k, k unused) and Greek
(24 letters alphabetical; or the 27 Greek numeral slots with m = 9). Moduli from the user: m = 6, m = 7.

T1 · generic brute force (any letter mapping, homophonic allowed)
- Signs: EVA letters, benches ch sh cth ckh cph cfh as single signs.
- Stage 1 family: marks = one sign or a pair from the 16 most frequent signs; mode count|type; marks before or
  after their base; nulls = none or one sign. Named extras: gallows {k,t,p,f} (count|type, before|after),
  benches with gallows split into gallows mark + ch, e-runs with nulls {n,r,l,i,q}.
- Stage 1 metrics on train lines only: K99 (types covering 99%), H2 of the unit stream, rectangle fill.
- Selection for Stage 2: K99 <= 30 first, then highest H2; top 8 plus named extras.
- Stage 2: S68 solveur unchanged except alphabet size (lambda 2, 1000 sweeps, T 400->5, seeds 1-4), train on
  80%, report held-out bits per letter of the best-train seed (S68 convention).

T2 · strict modular brute force (index = q*m + r exactly)
- m in {6, 7} for Latin and Greek alphabetical order; m = 9 for Greek numerals.
- Marks: count mode, one sign from the 16 most frequent or the gallows set; before or after the base.
- Bases: every m-subset of the 9 most frequent non-mark signs; all other signs are nulls.
- Every assignment of remainders to bases (m!), exhaustive, scored by bigram bits per pair on train.
  Units whose slot is past the alphabet break the stream. Required: at least 60% of signs kept.
- The 20 best per (text, language, m) are rescored with the 5-gram model on held-out lines.

Controls (all made before Voynich runs): Latin m=6 and m=7, Greek m=6 and m=7, Greek numerals m=9, each with
marks as e-runs and a 6% null sign. Negative control: order-3 Markov surrogate of the Voynich (no message).

Decision rules
- A control passes if its best held-out bits are within 0.6 of its plaintext bits; in T2 its true parsing
  must also be among its top 5. A failed control is reported first and its language/modulus is not scored.
- The Voynich supports the scheme for a language only if its best held-out bits are at least 0.3 below
  the surrogate's best AND within 0.6 of the matching control's plaintext bits. Otherwise: not supported.
- Everything here is exploratory, single run, no independent review.

## Addendum (written after T1 Stage 1, before any T2 result was read and before any T3 run)
- T1 Stage 1 selection failed its positive controls: the true parsing ranked 42/912 (Latin m6), 80/2442 (Greek
  numerals) and 24/912 (Greek m6) under "highest H2". T1 Stage 2 is not run as evidence under that rule.
- T3 · word sum: each word writes one letter; letter index = (sum of sign values + c) mod N, N = 22 for
  Latin, 24 for Greek. Values found by greedy hill-climb (6 restarts, up to 20 sweeps) on bigram bits over
  consecutive words in train lines; the best restart is scored with the 5-gram model on held-out lines.
  Positive controls: Greek and Latin plaintext written as Voynich words drawn by frequency among those whose
  sum under a secret random assignment gives the letter. Same decision rules as T2.
- T3 amendment (before any Voynich T3 run): greedy climb failed the Greek control on its first seed (held-out
  7.75 bits vs 3.84 plaintext). Replaced by heat-bath annealing on total bigram bits, T 400->5 over 200
  sweeps then 3 cold sweeps (S68 schedule). Greek control = development, Latin control = validation.

## Round 2 (written before any round-2 run)
- T4 · one row per word. Each Voynich word carries one row tag; every other kept sign is a remainder; letter
  slot = row*m + r; letters run on across spaces within a line. Tag readings: final sign, initial sign,
  first gallows (benches with gallows split, none = its own class), number of e (0..3+), number of i (0..3+).
  The most frequent `rows` tag classes take every assignment to rows; other classes break the stream.
  Bases: every m-subset of the 9 most frequent remaining signs, others null, at least 60% of signs kept.
  Every assignment of remainders, exhaustive, bigram bits per pair on train, best 20 rescored on held-out.
- T5 · Hebrew gematria. T2 machinery with Hebrew: alphabetical 22 letters with m = 6 and 7, and the numeral
  rows of nine (1-9, 10-90, 100-400; 500-900 empty), m = 9. Model: WLC (oshb.zip, SHA-256 607f76d5... as
  pinned by S118) without Psalms; Psalms is the control plaintext. Both reading directions: the reversed
  direction uses a model trained on reversed text; it has no separate control (same code by symmetry).
- New controls (T4 for every language and modulus, T5 for each Hebrew scheme) use a 2% null, because the 6%
  null made the earlier numeral control unreachable. T4 controls tag rows with a final sign.
- Same decision rules as T2.

## Round 3 · m-scan with key stability (written before any round-3 run)
- Texts: Voynich Currier A pages and Currier B pages ($L in ZL headers), each cut into two halves by
  alternating pages. Surrogates: order-3 Markov chains trained on A and on B separately, halves by
  alternating blocks of 20 lines. Controls: Latin (Macer), Greek (Dioscorides), Hebrew (Psalms) written with
  m = 5 (e-runs before the base, 2% null), cut to the sign count of Voynich A, halves by alternating blocks.
- Search: T2 strict scheme for m = 2..9, Latin / Greek / Hebrew alphabetical order. Marks: each of the 10
  most frequent signs or the gallows set, before or after the base. Bases: every m-subset of the 9 most
  frequent non-mark signs, others null, at least 60% of signs kept. Every remainder assignment. Each half
  is searched alone; its single best key (bigram bits per pair) is kept.
- Measures per (text, language, m): held-out 5-gram bits of each half's key on the other half (mean of
  both directions), and key agreement = share of sign positions given the same letter by both keys,
  over positions both keys decode.
- Controls pass if the lowest held-out bits fall at m = 5 and agreement at m = 5 is at least 90%.
- The Voynich supports modulus m for a language and Currier section only if, at that m, held-out bits are
  at least 0.3 below the matching surrogate's AND agreement is at least 50% and at least 25 points above
  the surrogate's. Otherwise not supported. The whole curve is reported either way.
- Round 3 amendment (before any round-3 run): round 2's Hebrew alphabetical controls failed because
  bigram-only scoring prefers decodings collapsed into vav (wrong keys 3.78 bits vs truth 3.98). Round 3
  scores keys by bigram bits per pair + 2 x KL(decoded letter frequencies || language frequencies), the
  S68 solver's frequency term with its lambda = 2. Invalid slots count as a letter with frequency 1e-4.

## Validity note (after round 3)
- Decoded samples: the Latin control's found key gives readable Macer; the Voynich and surrogate keys give
  repetitive strings. Under scribal noise (10-30% extra nulls, half that in wrong bases and dropped strokes)
  the strict search still finds the true key, but held-out bits rise to 4.72-6.50, so the rule "within 0.6
  of plaintext" would reject a real noisy cipher. The noisy ciphers beat their own order-3 surrogates by
  2.16 and 1.52 bits. From here on the verdict uses the surrogate gap (>= 0.3 bits) plus the decoded sample;
  no earlier verdict changes, since every Voynich row also failed the surrogate gap.

## Round 4 · glyph families as rows (written before any round-4 run)
- Tokens: benches, bench gallows, e-runs (e..eeee), i-runs with their final n/r/l/m, single signs.
- Families fixed by shape: G = k t p f (any of 24 orders), BG = ckh cth cph cfh (same order as G), B = ch sh,
  E = e ee eee eeee, N = n in iin iiin, R = r ir iir iiir, L = l il iil iiil, M = m im iim; single signs
  are one-variant families. Variant index = row; family = remainder column; slot = row*m + column.
- m in {6, 7}, 4 rows. Columns: every m-subset of the 12 families with >= 1% of signs; others null; at least
  60% of signs kept. Every column assignment and gallows order, exhaustive; score = bigram + 2 x KL on 80%
  train; best 20 rescored with the 5-gram model on held-out lines. Languages: Latin, Greek, Hebrew.
- Controls: each language written with columns G E N R BG L (natural order), 2% null s, m = 6.
- Verdict: control must recover its key; the Voynich must beat its surrogate by >= 0.3 held-out bits.
