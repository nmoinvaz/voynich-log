# T1036 · Independent recount of T847 (issue 639)

[Issue 639](https://github.com/nmoinvaz/voynich-log/issues/639). Recount of T847 (issue 450). Python 3.10 standard
library, one process at below-normal priority. Written before any count. The T847 scripts and tables are not opened
until the blind pass is committed. Only T847's README, its plan and the rule on 450 are used for the rule.
Manuscript transcriptions only. No decoding.

## Rule (from 450 and T847's README)

1. Parent line samples, built from ZL3b-n, IT2a-n and GC2a-n.
   - T709: paragraph-text lines (locus type starting `P`) in Currier A or B (ZL page `$L`) present in all three
     readings, matched by page and numeric line, with the same positive word count in all three, counted before
     any unreadable word is dropped.
   - T653: the same, and the first word readable in all three, and at least one later word readable in all three.
   - Frozen sizes from T847: T653 808 A and 1,068 B (1,876); T709 850 A and 1,110 B (1,960). Stop and diagnose if
     a size differs.
2. Pairs: ZL against IT2a, and ZL against GC2a (T637 pooled conversion), in each sample.
3. A line is eligible for a pair if every word is fully readable (a-z only after conversion) in both readings and
   the concatenated glyph tuples are equal (compounds parsed inside each word, then concatenated).
4. For each eligible line and index i, the word's span is its half-open `[start, end)` glyph offsets. A slot differs if
   either offset differs. Different starts are counted alone beside.
5. Report per sample and pair: parent lines, lines lost by reason (ZL only unreadable, other only unreadable, both,
   different stream), eligible lines, affected lines, slots, different spans, different starts.
6. Verdict: supported if slots, different spans and affected lines reproduce exactly in all four cells; refuted if
   one fails under that reading, with a concrete case; undecided if a check cannot run.

## Published numbers to compare against (not tuned to)

| Parent | Against ZL | Eligible | Affected | Slots | Different spans | Different starts |
|---|---|---:|---:|---:|---:|---:|
| T653 | IT2a | 1,221 | 3 | 9,097 | 14 | 11 |
| T653 | GC2a | 1,162 | 6 | 8,592 | 31 | 25 |
| T709 | IT2a | 1,251 | 3 | 9,213 | 14 | 11 |
| T709 | GC2a | 1,179 | 6 | 8,609 | 31 | 25 |

Coverage lost (ZL only, other only, both, different stream): T653 IT2a 70, 7, 8, 570; T653 GC2a 37, 160, 41, 476;
T709 IT2a 100, 8, 14, 587; T709 GC2a 56, 189, 58, 478. Each row sums with the eligible lines to the parent lines.

## Parse conventions chosen blind (before reading T847 or T442 code)

| Step | Blind choice |
|---|---|
| Line reader | `<page.N,flags>` then text; type after the flag char starting `P`; key is (page, int N); strip padding after `>` |
| Section | ZL page header `$L=A` or `$L=B`; pages with no `$L` are out |
| Tags | `<!...>` comments, `<%>`, `<$>`, `<@H=n>` removed; `<->` and `<~>` are word breaks |
| Word breaks | `.` and `,` both split; empty words dropped |
| `[a:b]` | first reading |
| `{xy}` ligature | braces dropped, content kept; a `'` inside makes the word unreadable |
| `@NNN;` and `?` | the word is unreadable, its slot kept |
| GC | each native character mapped by the pooled table in `results/t442/t442b_tables.json` (key GC), `?` or unmapped makes the word unreadable |
| Glyph tokenizer | `cth|ckh|cph|cfh|ch|sh|[a-z]` |
| Self-copy and plant controls | self-copy gives zero different spans; moving one cut by one glyph on k lines of the real eligible set gives exactly 2k different slots |

Each choice is a switch in the script. After the blind pass is pushed, the reviewed code is read and every convention
it fixes differently is listed in the unstated-steps table with its measured effect. Anything adopted afterwards is
reported as fitted, not as independent confirmation.

## Outputs

`results/t1036/{plan.md,checks.csv,unstated.csv,README.md}`; scripts `scripts/t1036_recount.py` and
`scripts/t1036_compare.py`. Two runs byte-identical.
