# T485 plan: readable inside-word variants as a source of new word types

Written before any scoring.

## Hypothesis (the scribe's process)

The scribe enciphers as in T466 (chart r2, q .5, m .25, fresh card at line starts, Latin). While
writing a word he sometimes adds or drops one stroke in a run of `e` or of `i`. The reader skips the
count: the word as written is not in the tables, so he tries the other counts until it is.

## The variant set, and why this one

One change per word: one maximal run of `e` or of `i` goes up or down by one, staying within 1 to 3.

- T412 (F446): the `e`-run and `i`-run counts are the only inside-word choices that are free of both
  the word frame and the neighbors, in A and B, in ZL and IT2a.
- T438 (F493): the runs are not a written long vowel; matching them needs random counts in half the
  words. T043: neighbors do not step through them as a count.
- Left out: `ch`/`sh` and `q` are set by the neighbors (F446); the `sh` plume and the `k`/`t` loop tie
  to neighbors and behave like letters (F398), so they are not choices a reader could skip.

## Readability

The reader reads a word from the tables. If it reads as nothing he tries the closing glyphs in the
last place (T466). Only if no closing glyph gives a reading does he try one stroke more or fewer in
each run, alone or with a closing glyph. The scribe makes a change only where this gives back the one
original reading; among the possible changes he picks uniformly. If there is none he leaves the word.
The changes draw from their own random stream, so rate 0 reproduces T466 draw for draw.

## Grid

Rate v (probability of attempting a change on a word): 0, .1, .25, .5, .75, 1.0. v = 0 is the m-only
setting.

## Controls (run and reported first)

1. v = 0, seed 461: A and B texts byte-identical to T466's chosen texts.
2. Every v, A and B: the reader with the key recovers at least 99% of the letters. Also reported: the
   share without knowing the stroke rule, the share of words changed, and the share of words where a
   readable change exists (the tables' capacity).

If 1 or 2 fails: control-failed, nothing further is scored.

## Selection, scoring and rule

Selection on A, seed 461: among v > 0 with the h2 gate passing (within .15 bit, both encodings), the v
with singletons closest to Voynich A's. If no v > 0 passes h2, B is still scored at the smallest v,
descriptively.

B, chosen v and v = 0, seeds 1 to 5, medians.

- Favored: B singletons within 10% of Voynich B's (relative), h2 within .15 bit in both encodings, and
  median T448 misses (of 12) not above the v = 0 median.
- Refuted: no v brings A singletons within 10% of Voynich A's while passing h2.
- Otherwise undecided. A control failure abstains.

Reachability: B needs 61.1% singletons against about 50% now, and B's h2 in characters is already .148
from the Voynich's. A favored result is possible but unlikely; the refuting one is open.

## Descriptive, fixed now

- Near-repeat excess at each scored setting.
- Ceiling: the same rates on A with the readability check removed (the text may not decrypt). This
  separates "the tables leave no room" from "stroke counts do not make enough new types".
- Premise check on the Voynich: singleton share with every `e` and `i` run cut to one stroke.
- The chosen v at T484's fitted B q, one set of seeds, if T484 picks a q other than .5.

Anything added after seeing results is labeled exploratory.
