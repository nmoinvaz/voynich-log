# T516: abugida with marks written as glyph groups

Fixed before any scoring. Issue #132, depends on T480 (#96, F581). Step 2 (a solver) is out of scope.

## Hypothesis

A scribe has one sign per consonant and writes each vowel mark as a short group of pen strokes: a run
of e or i strokes, or a ch/sh/bench group. T480's one-glyph class test cut those groups apart, so it
could not see the marks. Tokenizing the groups first should let the blind split find a mark class
that follows a base and never starts a word.

## Fixed glyph-group list (from STRUCTURE.md's free variants)

STRUCTURE.md names these as written variants of one sign or one stroke choice:

| Group | Source in STRUCTURE.md |
|---|---|
| `e` runs (e, ee, eee, ...) | e and i stroke counts are free like a tally (T412b, F444; T438, F493) |
| `i` runs (i, ii, iii, ...) | same |
| `cth ckh cph cfh` | the t/k inside a bench is the same choice as a plain t/k (T412c, F445) |
| `ch`, `sh` | the sh plume is the stroke that turns ch into sh (item 9, T383) |

Not grouped: p/f (a gallows class, not a stroke group), m/r (a line-end swap), a/o, l/r, y.

Tokenizer, longest match from the left on the word's glyph string:

1. at each position take the longest of: a bench (`cth ckh cph cfh`, 3), `ch` or `sh` (2), a maximal
   run of `e`, a maximal run of `i`;
2. otherwise one glyph.

Runs keep their length as a token (`e`, `ee`, `eee` are three symbols), since the count is part of what
is written. Runs of 4 or more are rare and fall under T480's 0.2% symbol floor. No other merging.
Arm B (descriptive only): every run collapses to one symbol (`e*`, `i*`).

## Positive control: Brahmi-coded Latin and Italian, marks as 1-3 glyph groups

T480's coding (`t480_abugida.plain`, `syllabify`): consonant sign, then a vowel mark for every vowel
but a; an independent sign for a vowel with no consonant before it. Latin and Italian Bibles, first
60,000 words.

- Consonant signs and independent vowel signs: one upper-case glyph each, assigned by a seeded shuffle
  (seed 516). At most 26 signs, so A-Z is enough.
- Mark signs: one lower-case group each, drawn by the same seeded shuffle from this menu:
  an `e` run, an `i` run, `ch`, `sh`, `cth` (1, 1-3, 2, 2, 3 glyphs). Latin has 5 marks, Italian 4.
- Free-count arm: the e and i runs get a length of 1, 2 or 3, chosen at random for each occurrence
  (the Voynich's runs are free, R .09-.18). ch, sh and cth are fixed.
- Fixed-count arm: `e`, `ii`, `ch`, `sh`, `cth`, each always the same.
- Upper-case base signs never merge with the lower-case groups, so the tokenizer's job is exactly the
  one the Voynich asks of it.

Pass: in both languages and both arms, T480's S1 and S2 both find a mark class with at least 90% of
its tokens true marks (purity) after the tokenizer. Otherwise control-failed, and the Voynich is not
scored.

Premise check (descriptive): the same control with every character a separate glyph (no tokenizer). If
it also reaches 90%, the tokenizer is not what the hypothesis needs.

Negative control (descriptive): the same Bibles as plain letters, through the same tokenizer. If the
Voynich is favored and plain letters pass the same bar, the result is not specific: undecided.

## Classes and splits

As T480, unchanged: symbols under 0.2% of tokens are not in the mark class; a mark class has 3-12
symbols holding 20-50% of all tokens; S1 minimizes mark-after-mark (MM), S2 minimizes MM plus
word-initial; exact search. MM and initial are shares of mark-class tokens.

## Decision rule

c = max(control MM share over the S1 and S2 splits of both languages and arms, 1%). The 1% stands for
slips of pen or transcription, as in T480; the control's own share is 0 by construction.

- Favored: S2 has MM <= 2c and initial <= 2c, in both Currier A and B (ZL3b), and plain letters do not
  also pass.
- Refuted: S1 MM >= 5c in both A and B (T480's line, unchanged). With S1 minimizing MM this is hard to
  reach, so the test can return favored or undecided in practice.
- Otherwise undecided.

## What would favor it over the strongest alternative

The strongest alternative is T480's reading: the Voynich has no mark class, and any class with low MM
is a set of ordinary letters. Plain letters pass MM alone, so the discriminating part is the word
start: marks never start words in the control (0%), plain letters start words 10-17%. Favored needs
the Voynich near the control (<= 2%), not near plain letters.

## Known before running

T480's descriptive rows already ran this tokenizer on ZL3b (runs of e and i joined, benches kept):
S2 initial 2.27% (A) and 4.22% (B), MM .22% / .34%. The expected outcome is therefore B failing the
2% line. The Voynich cannot be called untouched data for this question. The new evidence is the
control with grouped marks, the premise check and the rule applied to the full list.

## Descriptive, not scored

- IT2a A and B under the same tokenizer.
- Arm B (collapsed runs).
- Exploratory (labeled): where each group sits in the Voynich: share of its tokens that start a word,
  follow a base, and follow another group.

## Abstaining

A control failure says the blind test cannot find grouped marks, not that the hypothesis is false.
Nothing here reads any text or names a language.
