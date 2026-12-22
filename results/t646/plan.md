# T646 plan: which structure items hold in the independent transcription? (#255)

Written before any GC2a score. Manuscript statistics only. No decoding.

**Hypothesis.** STRUCTURE.md's items were measured on ZL and checked on IT2a, which share an alphabet and many readings.
GC2a is the only independent reading (F520). An item that is on the page, and not in EVA's way of cutting the glyphs,
returns there.

**Falsifier.** An item that turns to the other side in GC2a, or items that mostly miss their bars there.
**Competing explanation.** The item comes from how EVA's readers cut and spaced the glyphs. GC2a cuts them differently (v101
has one sign for `iin`, one for `ee`, six for `sh`), so it can go either way.
**What this cannot test.** All three readers saw the same pages, so agreement rules out the reader, not chance in the
pages. The v101 to EVA table was learned by aligning GC with ZL and IT2a. The paragraph marks in every file are the editor's.

## The physical process

A reader sits with the page and writes down what he sees. Two readers who look at the same strokes and disagree on where a
glyph ends will count different words, ends and openings. What survives a second alphabet was put there by the scribe's pen.

## Reader

`scripts/t646_run.py` runs each item's own script with its own arguments and answers every open of `ZL3b-n.txt` with GC2a in
EVA letters (T442's pooled table). IT2a is not swapped, so its rows, where a script prints them, are a second check.

- Unreadable tokens (1.9%) are dropped as each loader drops ZL's. A later word can then stand as line opener (T637).
- GC marks no drawing gaps. Loci with a gap in ZL or IT2a get a bare gap flag, T442f's rule. T434's scripts leave those
  lines out. Loaders that need the gap's place see an ordinary space there.
- GC marks uncertain spaces (`,`). They count as spaces, as in ZL.

Two scored scripts hold checks against ZL's own logged counts (T611, T630). Those checks run on ZL only.
T326 runs through T414's replay, which reproduced it exactly and leaves out context rows only.

## Control first

Each call runs on ZL through the same wrapper. An item's ZL value *returns* if every Voynich row equals the stored output
at printed precision. If the script changed after its stored run, the value must equal the finding at the precision the
finding prints. Otherwise the item is not scored. `controls.md` holds the result per call and is committed before any GC score.

Each script's own controls are run on GC's lines too. If one that the script requires fails there, the item is
**not testable** in GC and its value is not scored.

## Calls

| Call | Meaning |
|---|---|
| replicates | the item's original bar, in its per-transcription form, is met on GC in every cell the original needed |
| weaker | same side, misses the bar. An effect at chance also lands here and is marked "at chance" |
| contradicts | the other side at p < .05: a z of 1.645 or more the other way, a 95% interval wholly on the other side, or the script's own opposite verdict |
| not testable | the distinction or mark is missing in GC, or a required control fails on GC's lines |

For items that claim an absence (no key, no split words) "met" means the script returns the same negative verdict. Its
opposite verdict contradicts. A result between the two is weaker.

**Two clarifications, added before any GC score.** A claimed effect is contradicted only by the other sign at p < .05. Some
scripts call z < 2 "distinct" or "refuted"; that is a null, so it stays "weaker, at chance". A claimed absence or class
(spelled, context-set, word-like) is contradicted by the script's opposite reading. `scripts/t646_score.py` holds every bar
as code. It scores ZL and GC alike, and each ZL row must come out as "replicates".

**Verdict, fixed in the issue.** The structure stands if >= 80% of testable items replicate and none contradicts. In doubt
if any contradicts. Otherwise partial. The tally counts the scored rows below, one per claim with its own bar. As checks on
the counting, I also report it per task, per numbered item, and with the quoted rows added. They do not change the verdict.

## Scored items

ZL values are the published ones (A / B, or pooled). The last column says what the item needs from the alphabet. The
share is how purely the GC unit maps to one EVA string (T442b).

| Row | Claim | Script (finding) | ZL value | Bar per transcription | Distinction in GC |
|---|---|---|---|---|---|
| 1a | dropping both ends beats dropping the first | t219_core (F217) | 2.96 vs 2.11 / 2.37 vs 1.83 | both-off minus first-off >= .30 in A and B; Latin both-off <= 1.1 | glyph cuts, kept |
| 1b | about one glyph adapts at each end | t225_grid (F223) | best a2b1 / a1b1 | best cut has a >= 1 and b >= 1 in A and B; controls pick a1b0 and a0b0 | kept |
| 1c | the slot layers are tied | t395 (F418) | D .071 / .112 | D >= .05 in A and B; calibration passes | gallows, benches, `e`: kept |
| 1d | the word barely fixes `e` and `i` run lengths | t412b (F444) | R .138, .138 / .171, .088 | no run reads "spelled" (R below the lowest natural R) in A and B | `c C d` = e, ee, eee (.97, .97, .87); `i n m M` (.89-.98): kept |
| 1e | the gallows in a bench is the plain `t`/`k` choice | t412c (F445) | z 3.4, ratio .78 pooled | z >= 3 and ratio >= .5 pooled | `K H` vs `k h` (.95-.98): kept |
| 1f | neighbors set `q`, `a`/`o`, `ch`/`sh`, `l`/`r`, and in B `k`/`t`, `d` before `y` | t412d (F446) | context-set in all 10 cells | the same reading in all 10 cells | kept; `A` (239 tokens) is a guess between `o` and `a` |
| 1g | `e` and `i` run lengths follow no neighbor | t412d (F446) | free stroke in all 4 cells | the same reading in all 4 cells | kept |
| 1h | the body barely fixes its closer, in shared classes | t419b (F458) | R .160 / .218, Q3 .59 / .74 | "partly set by the body" and "declension-like classes" in A and B | closers `n r l m s y`: kept; `g` is not |
| 1i | longer bodies take shorter closers | t419d M1 (F460) | Delta -.200 / -.191 | "budget" for M1 in A and B | kept |
| 2a | the last glyph sets the next first glyph | t327 (F325) | MI z 33.3 / 102.2 | z >= 4 and outside all 200 nulls in A and B | kept |
| 2b | the same glyph is avoided across a space | t327 (F325) | O/E .73, z -6.8 / .80, z -6.8 | z <= -4 and outside all nulls in A and B | kept |
| 3a | the ending reaches the first glyph more than the rest | t389 item 3 on t335 `sep` (F454) | z 6.04 > 3.03 / 11.79 > 5.12 | first glyph z >= 3 and above the rest's z in A and B. T389 set this bar; T335 had none | kept |
| 3b | common words bend as rare ones do | t384_memorized (F396) | rho 1.83 / 1.01 | controls pass and rho's lower bound is above every exempt surrogate in A and B | kept |
| 4a | the junction stops at the line break | t380 (F389) | z -1.2, in-line median 20.6 | z < 2 with in-line median >= 4, pooled, unmarked pairs | `m y s d t`: kept |
| 4b | no junction hides under the margin glyph | t332 (F356) | z -.59 | z < 3 pooled | kept |
| 4c | an opening avoids the glyph of the opening above | t327 (F325) | O/E .48, z -7.9 / .77, z -5.3 | z <= -4 and outside all nulls in A and B | kept |
| 4d | the avoidance is of the glyph, not the word | t330 (F339) | z -2.3 | z < 2 pooled | kept |
| 4e | no word is split at a line end | t404 (F428) | z -.1 | z < 2 pooled | kept |
| 4f | word choice runs on across the break | t407 (F431) | D +.024 (-.025 to +.070) | interval includes 0, pooled | kept |
| 5a | an opening does not change its line | t326 (F324) | z 1.02 | combined z < 3 | kept |
| 6a | a word's first glyph echoes the word above | t358 (F354) | peak +.053, z 7.1 | peak >= .05, z >= 4, every control peak under half. IT2a missed this through one control | kept |
| 6b | the echo is not copied runs | t386_copy_runs (F414) | K -.006 (-.018 to +.005), midpoint +.059 | interval below the midpoint | kept |
| 7a | words couple to neighbors as natural words do | t367 (F375) | word-like / word-like | word-like in A and B | kept |
| 7b | no agreement between neighboring endings | t368 --page (F377) | .049 undecided / .048 copy-driven | neither layout reads agreement-like | kept |
| 7c | vowel-like glyphs sit where letters' vowels do | t391 (F402) | 1.22 vs 3.53 / 1.51 vs 3.08 | nearer the letter centroid in A and B | kept |
| 8a | words at line ends take `m` | t375 (F391) | +.142, z 36 | `m` excess >= .02 at z >= 5, pooled | `p Q P` = m (.92-.98): kept |
| 8b | paragraph ends take the same `m` | t377 (F385) | +.077, z 14.4, r +.89 | `m` excess >= .02 at z >= 5 and the vectors match at z >= 3, pooled | kept |
| 8c | lines ending in `m` are not fuller | t193_200 t194 (F196) | +2.4%, p .065 / -.5%, p .37 | not (>= +5% at p < .01) in A and B | kept |
| 9a | the plume ties to the next word | t383_context (F398) | z 7.4 | z >= 5 pooled | `1` vs `2 3 5 % + !` (.93-1.00): kept |
| 9b | the plume ties to nearby plumes | t383_context (F398) | z 5.1 | z >= 5 pooled | kept |
| 9c | the `k`/`t` loop ties to nearby loops | t383_context (F398) | z 6.1 | z >= 5 pooled | `h W` vs `k`: kept |
| 9d | the plume rises on a paragraph's first line | t383_context (F398) | z 11.9, O/E 1.18 | z >= 5 pooled with O/E > 1 | kept |
| 9e | the plume does not fall where space is tight | t383_context (F399) | long lines z .0, O/E .94 | not (crowd z >= 5 with O/E > 1) | kept |
| 10a | glyphs lock to word ends past any language | t402 (F426) | .777 / .807 vs .579 | languages and gibberish fall short of the lower of A and B | kept |
| 10b | no dyslexic swaps | t403 (F427) | .0080 / .0084 vs .0139 | both at or under the highest plain language | kept |
| 10c | labels close as text does | t409 (F433) | .924 in .921-.957 | inside the matched 99% interval | kept, `g` lost (1% of labels) |
| 11a | breaks ignore the next word | t434a (F494) | G -.115 (-.293 to +.078), bar +.261 | upper bound under half the greedy pours' G | widths in EVA letters: kept |
| 11b | the last word is sized to the room | t434b (F495) | F +.218 (+.178 to +.262), M +.073 | lower bound above M | kept |
| 11c | narrow lines hold fewer words, not shorter ones | t434k (F503) | e +.046 (-.029 to +.129), bar +.346 | upper bound under the bar | kept |
| 11d | no word is split across a break | t434g (F500) | E +.000 (-.000 to +.001), E_03 +.016 | upper bound under E_03 | kept |
| 11e | no paragraph ends on a lone word | t434l (F504) | 0 of 398, bar .050 | upper bound under the bar | kept; paragraph marks are the editor's |
| 11f | pages hold whole paragraphs | t434i (F501) | D +.008 (-.047 to +.064), bar +.091 | upper bound under E1/4 | kept; as above |
| L1 | the `y` excess at line starts is not a few formula words | t611 (F692) | top ten hold 33.5% / 37.2% | under 50% in A and B | kept |
| L5 | no alternation beyond the line above | t630 (F713) | 1.18 vs 1.42 / 1.11 vs 1.135 | lag-2 O/E at or under the chain's 95th percentile in A and B | kept |

44 rows. The rows of one script are not independent of each other, and 4e and 11d ask one question twice.

## Covered by other tasks

Moved out of the scored list by the coordinator, before any GC score. The ZL controls of L2-L4 had already run and returned.
They are not in the tally.

| Row | Claim | ZL value | Covered by |
|---|---|---|---|
| L2 | in A a gallows line is rarely followed by another, roles fixed (T636, F714) | O/E .559, p .0025 | T660 (#269) |
| L3 | in B the paragraph roles explain it (T636, F714) | O/E 1.05 inside, 1.07 across | T660 (#269) |
| L4 | `q` stands above `ch`, in that order (T643, F718) | 63 vs 37.1, 23 reverse, p 1.6e-7 | T651 (F729): replicates, 62 against 25 |
| - | every directed pair of line openings | T635's ten pairs | T658 (#267) |
| - | whether the three readings agree on line-final `m`, glyph by glyph | - | T659 (#268). Rows 8a-8c stay here: GC keeps `m` apart (`p Q P`) |

## Quoted, not rerun

| Claim | GC result | Source |
|---|---|---|
| line starts: shares of `y`, `t`, `ch` | 12 of 12 comparisons pass, largest change 6.7% | T637, F715 |
| unlike openings are tied (T635's bar). Its directed pairs and gallows went to T658 and T660 | MI z 7.0 / 12.7 (bar 4) | T637, secondary table |
| junction by pen classes (open question, not a numbered item) | p .041 / .056, bar .005: undecided, as in ZL | T442, F521 |
| the entry side holds the class part (no bar) | entry p .004, exit p .38 | T442, F522 |
| entry class with the rest fixed (open question) | p .050, bar .01: undecided; ZL p .008 | T442, F523 |
| B paragraphs end near half a line (open question) | H +.218 (+.126 to +.308), bar +.086: supported | T442, F524 |

## Not testable, listed before scoring

GC marks no drawing gaps, and no independent file does (T442).

| Claim | Why |
|---|---|
| 4: the junction stops at a plant stem (T328, F337) | needs the gap's place in the line |
| 4: words are not broken around stems (T410, F434; undecided in ZL) | same |
| 4: after a stem the word opens like a line start (T434c, F496); the end changes less (T434e, F498); it starts like a last word (T439c2, F518); it is sized to the room (T439d, F514) | same |
| 8: `m` recurs a little before stems (T375, F467) | same |
| `g` as a line-end sign (T421a) | GC's `*` maps to `g` and `m` alike (.46 each) and is dropped |

## Descriptive, no bar

These have a ZL value and no bar that the item passed, so they get no call. Where a GC value costs little I give it beside ZL's.

| Claim | Why no bar |
|---|---|
| 1: `qo-` goes with `k`/`t`, the ends hardly tie (T395) | exploratory pattern |
| 1: which side sets each switch (T412d2) | exploratory |
| 1: the trade-off as strong in generators (T431, F487) | exploratory |
| 4: the junction holds around circles (T384c, F397) | ZL's control failed; only IT2a was scored |
| 5: the margin column holds too little for an acrostic | premise check |
| 8: `r`, `l`, `o` fall as `m` rises; `m` for `r` (T375, F388) | sizes without a bar; the swap test names no partner |
| 8: no fold effect on `m` (T384a, F395) | control-failed |
| 9: no hand habit in the marks (T383b, F400) | control-failed |
| 10: 92-96% of words end in a closer; each glyph's own place; what follows `i`; uncertain spaces after `o` (T401, T402) | counts |
| line starts: `y` rare on paragraph first lines; `y` at page tops (T611, T638) | exploratory; T638 undecided |

The page-level facts and the Open and Ruled-out tables are not numbered items and are left out.

## Exploratory

Anything looked at after the GC scores, including why an item missed its bar, is labeled exploratory in the report.
