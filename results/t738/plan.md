# T738 · Line-edge word lengths at drawing gaps

Plan for [#341](https://github.com/nmoinvaz/voynich-log/issues/341). Fixed before the gate and before any observed D.

## Text

Paragraph lines of ZL3b-n (primary) and IT2a-n (beside), A and B apart, read as T721 reads them (T328's `lines`):
each reading's own `<->` marks, `,` as a space. A readable word is one of plain EVA letters. Length is in glyphs.

A segment is the part of a line between gaps. As in T721, a gap counts only with a readable word on both sides in the
line. A segment needs at least 3 readable words.

## Targets

- First: the first word of a segment that follows a gap.
- Last: the last word of a segment that a gap follows.

The token next to the gap must itself be readable. A segment between two gaps gives one of each.

D is the target's length minus the mean of the segment's other readable words, divided by the word SD of the section's
continuing lines in that reading (T667's scale). The interval is 2,000 whole-page draws, Random(738).

## Line traits

The continuing-line D of the same reading and section, recomputed with T667's code and checked against its published
rows: First (T704's variant i) for the first word, Main (the line's last word) for the last word.

## Power gate

Per reading, section and target. Each segment's lengths are sorted, so the gate reads no order. Each of 20 trials
(Random(738), restarted per cell) shuffles every segment and adds half the line trait times the SD to the target slot,
as T693 planted. Found means the planted interval excludes 0 on the line trait's side. Testable needs 16 of 20.
Unplanted trials found the same way are counted as noisy.

A's last-word trait is near zero (+.011 in ZL3b), so its cell is expected to be untestable.

## Verdict

Per target, on ZL3b. IT2a gets the same rule beside it.

1. No verdict if no section is testable.
2. Run trait if every testable section's interval excludes 0 with the line trait's sign.
3. Margin trait if every testable section's interval includes 0 and the size of its point is under half the line trait.
4. Else mixed.

## Beside, registered

- **Interior comparison.** A segment can contain the line's first or last word, which carry the line traits. A short
  line-final word among the others raises the first-word D, and a long line-first word among them lowers the last-word
  D. Both lean toward run trait. So the same D is scored with the line's first and last words dropped from the others,
  keeping targets with at least 2 others left. It has its own gate and the same rule. The registered verdict stays on
  the whole segment, and any disagreement is reported.
- The same targets against all other readable words of the line, with its own gate.
- Segment and target counts by section and hand (`$H`, ZL3b headers).

## Controls

- The segment reader, with unreadable words removed, gives T328's words and gap flags line for line.
- T667's Main and First rows reproduce.
- Every planted trial moves mean D by exactly the planted amount.
- Fixtures for segmentation, targets, D, the page bootstrap, the gate direction and the verdict boundaries, each with a
  planted fault that must fail.
