# T637 · GC2a line starts

Fixed before scoring #246. Use Glen Claston's GC2a-n in v101, with the [T442 sources and credits](../t442/sources.md).
The transcriptions describe the same pages. T442 learned the conversion on ZL and IT2a.
The GC reading and its conversion therefore provide different degrees of independence.

## Controls

- Reproduce T442b's cross-reference identity on common equal-count paragraph lines. Use the IT2a
  column of [T442b](../t442/t442b_map.md) against ZL and the ZL column against IT2a.
  Require .918 over 19,719 tokens and .914 over 18,299 respectively, rounded as published.
  Require the pooled column to match the stored JSON and its unreadable word count to match T442.
- Reproduce the T632 opening rows for ZL3b and IT2a, including first lines, at printed precision.
  Check a toy GC line with an unreadable opener and one repeated initial against exact counts.
  Check the T635 short-page fixture. Any mismatch stops scoring. Keep deliberate errors runnable.

## Reading and decision

Render GC using T442's stored pooled conversion. Import T632's line loader and exact within-line
expectation unchanged. An opening means the first readable word. For each initial, the share
is the number opening lines divided by all words with that initial in the sample. Compare
unrounded GC shares to ZL with relative tolerance 20% inclusive. Require both deviations from
their own expectations to have the same strict sign. Follow T632 for y, t and ch, in Currier A
and B, overall and on later lines. Replicated if all pass, not replicated if the same glyph and
line group fails in both sections, partial otherwise. Show paragraph openings separately.

Report unreadable words by original position (first versus rest), first and later lines,
and section, before removing any tokens. Count missing language labels separately. Track
whole lines lost and starts promoted from a later position, reconciling the readable stream
to T632. Also report the tested shares after omitting lines whose original first token was
unreadable, keeping the primary paragraph roles. This sensitivity check cannot change the verdict.

As a secondary measurement only, import T635's within-paragraph opening measures unchanged.
Use its frozen directed pairs, shuffle settings and gallows definition. The line shuffle
retains the lower line's paragraph role. Paragraph marks come from the IVTFF editor.
