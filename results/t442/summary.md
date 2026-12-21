# T442: the tests at their bars, replicated on a third transcription

T442 replicated the T430, T437, T439a and T439e tests on Glen Claston's v101 transcription (GC2a-n), rendered in EVA.
T439d could not be run. Each script's docstring fixes the statistic, null, bar and controls of the original test.
`plan.md` fixed the choice of transcription and the population rules before any GC number was computed.
Each controls file was committed before its scoring run. The original verdicts stand, and every GC result is a replication on GC.
Inputs: archive revision 816e49d8, IVTFF files fetched by the archive's `recover.py` with matching SHA-256 (`sources.md`).

## Which transcription, and why

| File | Who | P loci (ZL 4,119) | Word identity vs ZL / IT2a | Where ZL and IT2a differ: = ZL / = IT2a | Used |
|---|---|---:|---|---|---|
| VT0e-n | Takahashi again (voynichese.com copy) | 4,118 | IT2a .998 | n/a | no: same transcription as IT2a |
| RF1b-e/-er | Zandbergen, built automatically from GC and ZL | 4,119 | ZL .933 | n/a | no: built from ZL, gap lines identical (616 / 616) |
| GC2a-n | Glen Claston, v101, whole MS, early 2000s | 4,119 | .918 / .914 | .418 / .368 (434 vs 382, p .07) | **yes** |
| FG2a-n | Friedman's First Study Group, 1940s | 3,962 | .842 / .867 | .270 / .510 (p < 1e-19) | no: its readings side with IT2a |
| CD2a-n | Currier and D'Imperio, 1970s | 2,175 | .897 / .884 | .502 / .256 (p < 1e-10) | no: its readings side with ZL, and it covers half the text |

ZL and IT2a agree on .924 of words. GC agrees with each about as well as they agree with each other, and it does not
take one side's readings (`t442b_map.md`). FG and CD predate ZL and IT2a, so their lean is not copying from them.
It points to a shared source or shared reading habits, and a replication on them would not be independent.

The v101 to EVA table was learned by EM alignment, because neither the archive nor the acquisition plan holds a
published one. 53 of its 54 mapped units come out the same whether it is learned on ZL, on IT2a or on both. 1.9% of GC
tokens become unreadable (high-ascii codes, '?', rare units), as ZL's rare glyphs are.

GC2a's locus split, page variables and paragraph marks are the IVTFF editor's, not Claston's. GC2a has no drawing-gap
marks. So the junction tests drop GC's lines that have a gap in ZL or IT2a, and T439e takes its gaps from ZL or IT2a.

## Results

| Test | Original ZL / IT2a | GC | Bar | Controls on GC | Commit (controls / score) |
|---|---|---|---|---|---|
| T430 pen classes | S .299, p .029 / S .339, p .019 | S .259 (median .072), p .041: **undecided** | class-led if p < .005 | pass: class-led 10/10, identity-led 0/10 | 552dcba / d1b6696 |
| T430 Stolfi classes | S .532, p .040 / S .555, p .044 | S .494 (median .268), p .056: **undecided** | class-led if p < .005 | pass: 10/10, 0/10 | 552dcba / d1b6696 |
| T437 entry side, pen | S .576, p .004 / S .593, p .002 | S .511 (median .199), p .004 | none (exploratory); T430's .005 quoted | none in T437 | 3ccae79 |
| T437 exit side, pen | p .363 / p .344 | p .379 | none | none | 3ccae79 |
| T439a | S .620, p .008, z 32 / S .613, p .013, z 20 | S .524 (median .332), p .050, z 30: **undecided** | z_g >= 3 and p < .01 | pass: class-led 10/10, identity-led 0/10, word-type z < 3 in 10/10 | 552dcba / 3ccae79 |
| T439d | F .234 (.179 to .304) / F .111 (.061 to .222), bars .091 / .062 | not run: GC has no gap marks | CI lower > M | n/a | n/a |
| T439e | H +.256 (+.122 to +.375), bar +.110 / control-failed (14 paragraphs) | H +.218 (+.126 to +.308), 148 paragraphs, bar +.086: **supported** | H CI lower > H_plan | pass: plan plant +.086 (+.062 to +.110); second pour -.007 (-.035 to +.024) | 2db1cf9 / 46157ca |

- **The population rule does not explain the gaps.** On the same gap-free lines, ZL and IT2a give T430 pen p
  .031 / .020 and T439a p .014 / .019, near their full-text values. So the small GC shortfalls come from GC's
  readings, not from dropping lines.
- **The T437 pattern replicates.** In GC as in ZL and IT2a, the class pull sits on the entry side (pen p .004,
  Stolfi .011) and not the exit side (p .38 / .45). After a line break there is still no junction (glyph excess MI
  -.0015).
- **T439e on GC reuses paragraphs already scored.** 131 of its 148 paragraphs were scored in ZL, 97 by T439b and 34
  by T439e. So it shows that the half-line ending survives another transcriber's readings and widths. It does not
  show that the hump holds on unseen paragraphs. Full last lines are not rarer than in the pour here (.169 vs .151).

## Exploratory

- **GC's weaker T439a share sits where GC divides words differently from ZL** (`t442g_t439a_spacing.md`, chosen after
  seeing t442d). Where GC and ZL have the same token count, S is .536 for GC and .577 for ZL (2,064 lines). Where
  their counts differ, S is .493 for GC and .745 for ZL (1,403 lines). The within-word-type stroke share depends on
  how the transcriber divides words. Part of ZL's high S comes from the lines where its division is its own.

## Corrections

- **Two of the five candidates the issue listed are not independent by construction.** The archive's
  `000_README.txt` says RF1 was "created automatically as a combination of the GC and ZL transliterations". This is
  stronger than a shared editor. VT0e is Takahashi's transcription again, differing from IT2a "only in details
  related to unreadable characters".
- **Paragraph marks are editorial, not the transcribers'.** All IVTFF files got them from the editor. GC matches 737
  of ZL's 740 starts and FG 737 of IT2a's 739. T439e's "held-out" set depends on each transcription's uncertainty
  marks, but the paragraphs do not. Across transcriptions, every B paragraph of its kind has already been scored.
- **T437's line-break table header says "bits per pair", but the values are in nats.** `t430.mi` uses the natural
  log.
- **`t442_load.py` and `t442c_t430.py` were changed to write their derived files atomically** after the T430 and
  T439a controls had run (552dcba). The written content is unchanged.

## What it says about the scribe

A third reader's eye keeps two of the scribe's habits. The next word's first stroke follows the last word's end, and
this sits on the entry side. B paragraphs close at about half a line. Neither link depends on how Zandbergen or
Takahashi read the glyphs.

The stroke rule within word types is weaker in GC (p .05). Where two transcribers divide the words alike, it is
moderate in both (S .54 / .58). It is strongest in ZL at the places where ZL alone divides the words. Whether the
scribe's own spacing or a transcriber's reading makes that part is open.

## Open

- **T439d needs drawing-gap positions that no independent transcription has.** GC and FG mark none, CD leans on ZL
  and RF copies ZL's. Gap positions coded from the images would test it, and would also serve T439c3.
- **T439e is replicated on readings, not on units.** A decision on unseen units needs a new unit, such as last-line
  fill measured on the images.
- **T439a's dependence on word division.** One test: score T439a only at spaces that ZL, IT2a and GC all mark, with
  the rule fixed first.
- **The v101 table is learned, not quoted.** It should be checked against Claston's own alphabet chart or
  Zandbergen's table, if either is added to the acquisition plan.
- **Why FG sides with IT2a and CD with ZL.** Did Takahashi consult FSG, and did ZL's 1999 work use the
  Currier-D'Imperio readings in the interlinear file? This decides whether either can ever serve as a replication.
