## T706: does an A scribe who tests the room before a join fit A's last word? (plan, fixed before running)

### Hypothesis

T703 found the pair's long A last word on run-together words, which the filler writes without testing the room.
A scribe who writes the units apart when the join would pass the margin removes that cause.

### Arms

T595's A scribe (T535, six tables, seeds 980-984), run through T703's code. Generated text only.

| Arm | q, the room check before a join | p, T699's margin respelling | Use |
|---|---:|---:|---|
| q 0 | 0 | 0 | control, T595's A |
| q 1 | 1 | 0 | scored |
| q 1, p 1 | 1 | 1 | scored |

q is 0 or 1 here, so the check takes no random draw.

### The habit

The filler first decides to join, at its rate of .08, as before. At q 1 the scribe then compares the joined word
with the room left. If the line would pass the margin, the second unit is an ordinary next word instead.

Readings fixed here:

- The margin counts glyphs only, and a space takes none. So a unit refused a join never fits on the same line in
  the spelling drawn for it. At p 0 it always starts the next line, on a fresh card.
- At p 1 the margin habit applies to it like to any other word. A narrow spelling that fits keeps it on the line,
  written apart. It does not carry over the narrow spelling of the word it was to join.
- The unit counts as one of its paragraph's words. A join refused after the paragraph's last word gives the
  paragraph one word more. These are counted.

### Scoring

- D is T667's, through T695's code, as in T703.
- The 12 A traits are read as T478 does against q 0 on the same seeds, with T595's Voynich values. n0 is the q 0
  seeds holding a trait and n the arm's. Kept if n >= min(n0, 4), lost if n <= n0 - 2, else neither. "Keeps all 12"
  means all 12 read kept.
- A text is sound if it reads back and passes T595's checks.

### Verdict

- **Fits** if q 1 or q 1, p 1 puts A's median D in -.089 to +.111 and keeps all 12.
- **Refuted** if neither brings A's median D below +.15.
- **Partial** otherwise.
- An unsound text in an arm that decides the verdict gives control-failed.

### Controls, before any q 1 text

1. q 0, p 0 equals `results/t595/A_seed980..984` byte for byte, its trait values equal `runs_A.json`, its D
   equals T695's, its hashes equal T703's A p 0, and it reads back.
2. q 0, p 1 at seed 980 gives T703's A p 1 hashes and D. The new code leaves the margin habit alone.
3. ZL through T667's code gives B -.245 and A +.011.
4. The split's lines add up to D.

A failure of 1-4 stops the run.

Checked on every q 1 record: no line holding a run-together word passes the margin. A failure voids that record.

### Beside

For every arm:

- T703's split of D by what ends the line, and whether the last word is run together.
- Join rate: joins made over units written. Joins refused, and those that stayed on the line.
- Paragraph-final and first-word D (ZL A +.465, +.181).
- Split share as T592 defines it, on the whole section (Voynich A 33.2%).

### Can the evidence go both ways?

In T703's split at p 0, joins that passed the margin give +.216 of D, joins with room left +.153 and one-unit last
words -.119. The habit removes only the first. Whether the rest lands in the band, and what refusing joins does to
the 12 traits, those numbers do not say.

### Not done

No q between 0 and 1. No change to the join rate, to paragraph ends or to B.
