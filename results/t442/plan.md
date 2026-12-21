# T442 plan: which transcription, and what each replication fixes before scoring

Written after the survey (`t442a_survey.md`) and the alphabet tables (`t442b_map.md`), before any test statistic was
computed on a new transcription.

## Qualification

| File | Transcriber, date | Coverage (P loci of ZL's 4,119) | Word identity vs ZL / IT2a (ZL vs IT2a .924) | Where ZL and IT2a differ: equals ZL / IT2a | Decision |
|---|---|---:|---|---|---|
| VT0e-n | Takahashi (voynichese.com copy) | 4,118 | IT2a .998 | n/a | excluded: same transcription as IT2a |
| RF1b-e, RF1b-er | Zandbergen, built from GC and ZL | 4,119 | ZL .933 (er) | n/a | excluded: built from ZL; gap lines identical to ZL's (616 / 616) |
| GC2a-n | Glen Claston (v101), early 2000s, whole MS by one person | 4,119 | .918 / .914 | .418 / .368 (434 vs 382 of 816, binomial p .07) | **used** |
| FG2a-n | Friedman's First Study Group, 1940s, via Reeds 1994 | 3,962 | .842 / .867 | .270 / .510 (312 vs 589, p < 1e-19) | excluded: its readings side with IT2a's; its paragraph marks match IT2a's 737 of 739 |
| CD2a-n | Currier and D'Imperio, 1970s | 2,175 | .897 / .884 | .502 / .256 (263 vs 134, p < 1e-10) | excluded: its readings side with ZL's; half the text |

Word identity is on lines with the same token count, each native file rendered with the table learned on the other
reference. FG and CD predate ZL and IT2a, so their lean cannot be copying from them. It means a shared source or
shared reading conventions, and a replication on them would not be independent of IT2a or ZL respectively.

GC's alphabet maps to EVA by the pooled table in `t442b_tables.json`. 54 v101 units are mapped, 53 of them the same
whether learned on ZL, on IT2a or on both. 1.9% of GC tokens hold an unmapped unit, a high-ascii code or '?', and
become unreadable, as ZL's rare glyphs are. The archive and the acquisition plan hold no published v101 to EVA table,
so the table is learned, not quoted. It was not checked against Claston's or Zandbergen's own tables.

What in GC2a is not Claston's: the locus split and order, page variables ($L, $Q, $H) and paragraph marks come from
the IVTFF editor (README: locus definition changed significantly; paragraph marks added to all files). GC2a has no
drawing-gap marks.

## Replications on GC

| Original | Script | Bar (from the original) | Controls (from the original, on GC) |
|---|---|---|---|
| T430 (F485) | `t442c_t430.py` | class-led if p < .005; refuted if S <= random median | class-led p < .005 in >= 9/10, identity-led in <= 1/10, both partitions |
| T439a (F511) | `t442d_t439a.py` | supported if z_g >= 3 and p < .01; refuted if z_g < 3 or S <= random median | class-led p < .01 in >= 9/10; identity-led <= 1/10; word-type z_g < 3 in >= 9/10 |
| T437 (F492) | `t442e_t437.py` | none (exploratory); T430's .005 quoted | none (T430's cover the pairs) |
| T439e (F515) | `t442f_t439e.py` | supported if H CI lower > H_plan; refuted if CI upper < H_plan | plan plant CI excludes 0; second pour CI includes 0 |

- In-line junction tests drop GC's paragraph lines that have a drawing gap in ZL or IT2a, so no GC junction spans a
  drawing (ZL and IT2a exclude gap junctions by their own marks). ZL and IT2a on the same gap-free lines are reported
  as descriptive rows, to show what the restriction alone does.
- T439e counts a line as having a drawing gap when ZL or IT2a gives it one. Every B paragraph of its kind was already
  scored in ZL (T439b or T439e), so this replication tests the readings, not unseen units.
- T439d (F514) cannot be replicated: GC has no gap marks, and CD, the only candidate with its own, is excluded.
  Moving ZL's gap positions into GC would select the lines where GC spaces as ZL does, which mostly repeats ZL.
- Each new result is a replication on GC. The original verdicts stand. Controls run first and are committed before
  scoring. Anything chosen after seeing GC numbers is labeled exploratory.
