# T703 · Does the margin habit replicate on fresh seeds and fit A too?

Issue #306. Committed before any observed value. Generated text only.

## The habit

T699's, with its code imported unchanged. A scribe at his desk sees the room left at the margin. When the next word
in his normal spelling would pass it, with chance p he takes the shortest spelling his tables allow. If that fits
he writes it on the line. If not, he breaks the line as before.

## Arms

| Arm | Section | p | Seeds |
|---|---|---|---|
| Replication | B (T581's scribe) | 0, 1 | 985-989 |
| A | A (T535's scribe, T595's arm) | 0, .5, 1 | 980-984 |

In A the line filler is `t521_nearest_spelling.place`. It has no pen lifts. Where T699 keeps the narrow spelling
"until the pen is next up", A keeps it for the units run together onto that word. Run-together units get no room
test, as before.

## Scoring

- D as T667 defines it, through T695's `stored` and `measure`. A seed median per arm.
- The 12 fitted traits against the section's Voynich bands. n0 is the number of p 0 seeds, on the same seeds, that
  hold a trait, and n the number in the arm. Kept if n >= min(n0, 4). Lost if n <= n0 - 2. Else neither.
  "Keeps all 12" means all 12 read kept.
- A text is sound if it reads back at 98.5% or more with no shared code and no changed edge (and for B, no broken
  cap). An arm with an unsound text is control-failed. No seed is replaced.

## Verdicts

- **Replication:** replicated if B's p 1 median D lies in -.294 to -.196 and all 12 B traits are kept. Failed
  otherwise.
- **A fits** if some p puts A's median D in -.089 to +.111 and keeps A's 12 traits.
- **A refuses** if no p brings A's median D below +.15.
- Otherwise A is **undecided**.

## A's p 0 D, split by what ends the line

In this generator a line ends two ways: the paragraph runs out, or the next word would pass the margin (an overrun
break). "Room left" is read as the glyphs still free at the end of the line: the margin width minus the glyphs on
it. It is negative when a run-together word has already passed the margin.

Each line T667 keeps gets its own D term, on the text's one scale. Groups:

- paragraph end;
- overrun break, by room left (below 0; 0 to 2; 2 to 4; 4 or more, lower edge included), each split into a last
  word of one unit and a run-together last word.

The overrun-break groups' shares times means add up to the text's D. The room left counts the last word itself, so
the bins describe where the long words sit and do not by themselves show cause. The reading of the cause is: if
run-together last words carry most of the positive D, the long last word comes from the unchecked join.

## Controls, before any observed value

1. A at p 0 equals `results/t595/A_seed980..984` byte for byte, its trait values equal `runs_A.json`, its D equals
   T695's, and it reads back.
2. This runner reproduces T699's B records at seed 980, p 0 and p 1: same text hashes and same D.
3. ZL through T667's code gives B -.245 and A +.011.
4. The split's lines are T667's lines: same count and same word lengths, and the overrun-break groups add up to D.

A failure of 1-4 stops the run.

## Beside

Paragraph-final and first-word D for every arm (ZL A +.465, +.181; B +.265, +.148). Overruns, looks, fits, and the
share of line-final words the habit spelled.

## Can the evidence go both ways?

Yes. Fresh seeds can put B's median outside the band (p .5 sat .009 outside it, and one p 1 seed .002 past its far
edge). In A the habit can only act on overrun breaks. If A's long last word comes from joins, which the habit does
not test, D may stay high.

## Not done

No other p. No new habit for joins or paragraph ends. Anything noticed after the numbers is labeled exploratory.
Texts are not committed; their sha256 are.
