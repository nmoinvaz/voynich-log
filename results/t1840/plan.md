# T1840 plan: the combined cipher scribe on fresh seeds

Issue #1448. Written before any seed from 720 to 724 is generated. A build task: it writes our own cipher text
only, decodes nothing and fits nothing.

## Scribes

Plaintext, layout and base settings are T535's: Latin Bible (`vx.bible`), the page and paragraph skeleton of ZL3b,
languages A and B.

| Scribe | Tables | Run-together rate | Chart strictness B, A | Joining step | Line cycle |
|---|---:|---:|---|---:|---|
| T535 | 6 | .08 | .70, .50 | none | none |
| Combined | 4 | .08 | .90, 5/7 of .90 | .10 | T1837's, first word only |

The combined scribe is T1839's chosen cell (`join_j010_n4_q090`) plus T1837's cycle: each line's first word is
written from the next table group, the first line of a paragraph starts at the first group and carries one gallows
before its first word, and the reader strips that gallows.

**Group order with four tables (chosen here).** T1833's order is `beta3+gamma2|beta1+gamma1|alpha+beta2`. The
four-table desk holds alpha, beta1, beta2 and beta3. Each group keeps its place in the order and drops the tables
that are not on the desk: `beta3 | beta1 | alpha+beta2`. A letter pair the group cannot spell is drawn from all
four tables, as T1837 draws it from all six. The other reading, first words written from six tables, contradicts
"4 tables" and is not run.

`scripts/t1840_scribe.py` imports both harnesses. The two tasks each have their own word loop, so this script holds
one merged loop with the joining step (T1836) and the cycle (T1837) switchable. Controls 1 and 2 test it.

## Controls, run first and committed before seeds 720 to 724

A failed control stops the run as control-failed. Nothing is scored.

| # | Control | Pass bar |
|---|---|---|
| 1 | Positive: merged loop, cycle off, B seed 700 | every field of T1839's record `B_join_j010_n4_q090_seed700` and its extra measures equal; lines and layout equal to T1839's committed hashes |
| 2 | Positive: merged loop, joining off, 6 tables, q .70, cycle on, B seed 700 | every value of T1837's `first\|B\|700` record equal; `first_B_seed700` lines and layout byte-identical |
| 3 | Instrument on the manuscript | directed pairs and opening MI equal T1833's committed manuscript values; T549's four equal T549's logged values; whole-word share 27% (A) and 18% (B) |
| 4 | Negative: combined B seed 700 read with each quire's spellings dealt at random | under 50% of letters |
| 5 | Negative: that text with lines shuffled inside paragraphs, 20 times | mean absolute opening MI z (T549) at most 2 |
| 6 | Negative: that text with words shuffled inside lines | absolute edge MI excess at most .01 |

## Run

Both scribes, A and B, seeds 720 to 724: 20 texts. No task has used these seeds.

## Traits and bands

A band is around the manuscript's value v in the same Currier language. "Fitted" means a piece built since T535
was chosen or judged by that trait.

| # | Trait | In band | Fitted by |
|---:|---|---|---|
| 1-12 | T448's 12 traits, as T535 scores them | `scorecard.match`: within max(.25 v, floor); drift by yes or no | T1835, T1833, T1839 (miss counts) |
| 13 | Echo peak (T549) | .028 to .088 | no |
| 14 | Same opening as the line above, O/E (T549) | within .10 of v | no |
| 15 | Opening MI z inside paragraphs (T549) | within 25% of v | T1837 |
| 16 | Same word twice in a row, O/E (T549) | within .15 of v | no |
| 17 | Opening o>q O/E (T586) | within 25% of v | no |
| 18-20 | Opening q>ch, q>sh, d>q O/E (T586) | within 25% of v | T1833 |
| 21 | Gallows after gallows O/E (T586) | within 25% of v | T1833 |
| 22 | Opening MI, paragraph line 1 to line 2 (T586) | absolute z under 2 | no |
| 23 | Singletons | within 10% of v | no |
| 24 | Split share, full section | within 25% of v | T1835 |
| 25 | h2 | within .15 bit of v in characters and in glyphs | no |
| 26 | Whole-word share of the link (T242) | within 25% of v | T1839 |

Bands chosen here:

- 13, 14 and 16 are T549's published limits. 1 to 12 are the scorecard's.
- 23 to 25 are the limits tasks since T461 have used. 26 is T1839's.
- 15 and 17 to 21 had no published band. They take the scorecard's 25%, with no floor.
- 22: the manuscript shows no tie from line 1 to line 2 (z .86 in A, .38 in B). Its MI in bits is mostly sampling
  bias, so a share of it is a poor band. A scribe is in band if it also shows no tie at T1837's bar of z 2.

**Unfitted traits** are 13, 14, 16, 17, 22, 23 and 25. This is about the pieces built since T535 only. T535's own
earlier settings, shared by both scribes, were partly chosen on singletons, split share and h2.

**Letters read back** by the fixed key is shown beside the traits with a bar of at least 99%. It is not counted:
the manuscript has no value for it. The README also gives each count with it added.

## Counting

A trait is in band for a scribe when at least 3 of the 5 seeds are in band. Each table shows the median, the range
and the seeds in band. A scribe's count is the number of traits in band, out of 26, and out of 7 unfitted.

## Decision rule

- H1: in a language, the combined scribe has more of the 26 traits in band than T535.
- H2: in a language, the combined scribe has more of the 7 unfitted traits in band than T535.
- **Supported:** H1 and H2 hold in A and in B.
- **Refuted:** H1 fails in A and in B.
- **Mixed:** anything else.
- **Control-failed:** any control fails.
- **Undecided (abstain):** any of the 20 texts cannot be written, or a combined text reads below 99%.

## Runs

`PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B scripts/t1840_scribe.py REPO BIBLES WORK DL OUTDIR SLOTDL STAGE`,
2 processes, each text in a fresh fork. The held-out stage runs twice, at PYTHONHASHSEED 0 and then 1, and the two
outputs must be byte-identical. Set order: B seed 720 of each scribe at PYTHONHASHSEED 0 to 4.

Inputs (SHA-256): ZL3b-n.txt `bf5b6d4ac1e3a51b`, Latin.xml `5bba9f75c06858a2`, naibbe_tables.csv `434683bbae338737`.

## Output

`results/t1840/`: `plan.md`, `controls.json`, `controls.md`, `t1840.json`, `t1840.md`, `hashseeds.json`,
`README.md`, `t1840.svg`, and the combined scribe's held-out texts.
