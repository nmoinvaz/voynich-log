# T695 · Does a generator shorten a line's last word?

Fixed before any D was computed on a generated text (#298). Seen before this plan: T667's Voynich
values, the stored texts' layouts, word counts and glyph units.

## Measure

Import T667's code and the T663 modules it uses. `t663_lines.collect` selects the lines,
`t663_length.d` scores them, `page_ci` gives the 2,000-page bootstrap and `t667_length.exact` the
shuffle null SD. Word length counts EVA glyphs (`glyphs` on the joined word). The SD scale is the
population SD of all words on the eligible continuing lines of that text.

A generated text enters as T667 takes a Voynich section: one block per paragraph, and a vocabulary
of the text's own interior words. T667's rules then apply unchanged. A line's first word is dropped
when it looks like the second half of a split (seen nowhere inside a line, or the join with the word
before is commoner), and the line before it leaves the main sample. Each seed is its own text.

## Texts

- **Pair (T595):** `results/t595/{A,B}_seed980..984`, its pages and paragraphs.
- **Arm c (T649):** `results/t649/c/{A,B}_seed980..984` at commit da372be9. A's further seeds
  1040..1044 are shown beside.
- **Timm:** T458's port, seeds 19, 1, 2, 3 of 1,200 lines (T686's). Paragraphs are the generator's
  own, also split at 29-line pages as in T686's own-paragraph cut.

## Controls, before any generated D

1. T667's line counts and values for all six Voynich readings through the same functions.
2. ZL's words passed through the adapter that builds the generated blocks give the same rows.
3. T595: `results/t595` holds no hash list. The sha256 of each of the 20 files used must equal the
   file on its source branch, agent/t595-two-scribes at 664b29d.
4. Timm: each seed's sha256 equals T686's `check.json` (4f04ac68), and seed 19 equals the stored
   port output.
5. Glyph count of every joined word equals the stored unit count.

Any failure stops the run.

## Rule

From #298, on the median D over seeds 980-984. **Makes** the trait if B is in [-.294, -.196]
(within 20% of -.245) and A in [-.089, +.111] (within .1 of +.011). **Misses** if B is above -.1.
Else **partial**.

The pair decides. Arm c is read by the same rule. Timm has no A and B: its median over the four
seeds is placed against B's bands and A's, and reported as such.

## Beside, not in the rule

- Per seed: D, 95% page interval, null SD, D over null SD, lines kept and dropped.
- T667's secondary values: paragraph-final lines and the first word.
- D on every non-final line of four words or more, without the split rules.
- Timm pooled over 4,800 lines, and with 29-line pages as paragraphs.
