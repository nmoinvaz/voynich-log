# T1539 · Recount of T641 (#1142)

Written and pushed before any count. Python 3.14 standard library, `-I -B`, one process, nice 10,
on macOS. The issue names surface-laptop-4 and Python 3.10. The coordinator assigned this Mac.

## What was read

`results/t641/`, `results/t632/`, the T641 and T632 task rows, F721, and #1142. No t641 or t632
script, import or log was opened. The recounter did not write either task and holds no memory of
their code.

Exposure to disclose: a search of `findings.csv` for "T641|T632" also printed rows F1035, F1088,
F1220, F1257, F1339 and others that mention those tasks. They say T641's continuation rule is not
fully stated in its reports, that T632's ZL reading joins words at `<~>`, that words outside a-z
are unreadable, and that one IT2a share is an exact tie. The T632 steps below use the two ZL
conventions. They are known, not independently chosen.

To learn the XML layout, one file head per collection was printed and the distinct zone and line
labels were listed. Nothing was counted.

## Seen in the reports before counting

F721 says the five failing manuscripts have "406-443 later lines". The T641 table gives L1 398
later lines (415 physical lines less 15 first lines and 1 empty, from 414). The count below
decides which is right.

## Parse steps: manuscripts

1. Verify the SHA-256 of all files in `results/t641/SHA256SUMS` and of the manifest itself. Read
   the manifest's `.xml` files under `~/Source/voynich-log/dl`, in manifest order.
2. Manuscript by folder: H318 L1, CLM13027 L2, Latin16195 L3, BIS-193 L4, Mazarine915 L5,
   UBL758 L6, PalLat373 L7, bnf_fr_412-wauchier F1, bnf_fr_1728 F2, BnF_Naf_27401 B1,
   BnF_fr_263 B2, Lisboa 134 and 135 B3. Latin: L1-L7 and B3. French: the rest.
3. Blocks: `TextBlock` in document order, with no tag or a label starting `MainZone`.
4. Lines: `TextLine` with no tag, `DefaultLine` or `Main`. Text is the `String` `CONTENT`
   values joined by a space.
5. Tokens: NFD, drop combining marks (category M), case fold. A token is a maximal run of
   `isalpha` characters. A line counts if it has a token.
6. First line: the first counted line of a block, or a line whose text starts with a pilcrow
   (`¶`, `⁋`, `⸿`). All other counted lines are later lines.
7. Vocabulary: tokens other than the first and last of every counted line, pooled by language.
8. For each later line, with the previous counted line of the same block as predecessor, test in
   order and remove the initial token at most once:
   - Marked: the predecessor's text ends in a hyphen (`-`, `‐`, `‑`, `⸗`) or `=`.
   - Joined: predecessor's last token plus the initial token occurs in the vocabulary, more often
     than the initial token alone.
   - Rare: the initial token is absent from the vocabulary and the predecessor's text does not end
     in `.`, `;`, `:`, `!`, `?` or `·`.
9. A later line with no token left is Empty. Removed share is (Marked + Joined + Rare) over
   physical lines less First.

## Measurement and controls

- Tested lines: later lines with a token left. Eligible letters: initials of at least 100 words
  in them.
- For letter c and line with k of n words starting c, p = k/n, E = sum p, V = sum p(1-p), in exact
  fractions.
- Low feasible: m = floor(.4 E) is at least the number of lines made only of c words, and
  (E-m)/sqrt(V) >= 5. Best low z is the largest (E-m)/sqrt(V) over letters meeting the first
  condition. High feasible: h = ceil(2.4 E) is at most the number of lines holding a c word, and
  (h-E)/sqrt(V) >= 5.
- Planted pair: the feasible low letter with largest E, then the feasible high letter, other than
  it, with largest E.
- Voynich-sized: one eligible letter with O >= 2.4 E and z >= 5, another with O <= .4 E and
  z <= -5.
- Each manuscript starts `random.Random(641)` and shuffles the words of each tested line in line
  order, 20 times. Each shuffle is checked for a flag. A copy is planted: in line order, swap the
  opener of lines opening with the low letter for their first other word until the count is m,
  then swap a high word to the front until the count is h. Found if both letters meet both
  criteria. An infeasible plant counts as a miss.
- The gate fails for a manuscript with more than 1 flag or fewer than 18 finds. If any fails, no
  observed opening share is computed.

## T632's ZL and IT2a rows

`dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`. Loci of type P. A new paragraph starts at a page change,
an `@` locus or `<%>`. Strip comments and tags, `<~>` joining and `<->` splitting. Keep the contents
of `{}`, take the first alternative of `[a:b]`, split at `.` and `,`. A readable word is all a-z.
Lines with none are dropped. Section is the page's `$L`. The opener is the first readable word;
classes are words starting `y`, `t` or `ch`. For All, Paragraph later and Paragraph first: O, the
class's word total, O/total, E/total and z = (O-E)/sqrt(V).

## Tolerances

- Counts, letters, exact expectations and exact z: equal to the last printed digit. A printed
  value matches if it lies within half a unit of its last digit of the recount, so an exact tie
  passes either way.
- Draw-based values: |T641 - recount| <= 4 sqrt(SE_t^2 + SE_o^2) + half the last digit, with the
  draw counts T641's code ran. Until that code is read, 20 per manuscript and 240 pooled. At 0 or
  all hits, each SE is sqrt(pbar(1-pbar)/n), pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2). This
  gives:

| Value | Tolerance in count |
|---|---:|
| Flags, one manuscript, 0 of 20 in both | 4.36 |
| Flags pooled, 0 of 240 in both | 4.49 |
| Plants found, 20 of 20 in both | 4.36 |

- A plant with no feasible pair is exact: 0 of 20.
- If T641's code depends on set or dict order, the value is reported over hash seeds 0 to 4 and
  judged by the spread.

## What decides the verdict

Deciding: every number in F721; the counts table of T641's README; both tables of `t641.md`;
the five failing manuscripts and the resulting stop (control-failed, no opening scored); and
T632's 36 ZL and IT2a opening rows.

Not deciding: the split fixture and synthetic-line results, whose inputs no report states; the
coordinator's "rerun here"; the mutation table. These are not recomputed.

Blind values come from the steps above. After they are pushed, T641's code may be read. Each step
it takes that the reports leave open goes to `unstated.csv` with its effect, and the numbers are
judged under it.

supported if every deciding value matches and the gate outcomes and call follow. refuted if one
fails, with a concrete case. undecided if a check cannot run.
