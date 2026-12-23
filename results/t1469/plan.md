## T1469 plan: independent recount of T419b (issue #1072)

Written before any count. Sources read: the issue, results/t419b/t419b.md, T419's and T1469's task
rows, findings F457-F461 (F458 is the one recounted).

### Seen beyond the allowed list

* STRUCTURE.md line 39, one paragraph restating F458 (no new step).
* T431's task row ("Word = body + closer (T419b's split) ... over tokens with both parts").
* One memory-note line saying T419b's no-class plant Q3 follows the hash seed (also in the issue).
* Earlier tasks read other scripts (t201_205, t156_161, t162_169, t184_192, t177_183, t193_200,
  t062_burst, t252_joins, t342_near_repeats, t057_edge_cells, t045_separators, vx, T142/T146,
  T125/T126, t418b_head_by_section). None is a T419b script.

No T419 script or log has been opened.

### Parsing (my reading; the report states none of it)

| Step | Primary reading |
|---|---|
| Files | dl/ivtff/ZL3b-n.txt, IT2a-n.txt |
| Lines | paragraph loci (type P) only |
| Language | page header $L = A or B |
| Words | split at `.`, `,`, `<->`; comments and `<...>` tags removed |
| Alternatives | first reading of `[a:b]` |
| Braces and `'` | braces removed, letters kept |
| Unreadable | a word with any character outside a-z is dropped |
| Glyph units | cth, ckh, cph, cfh, ch, sh, else one letter |
| Closer | the last unit plus the run of a, o, e, i units just before it |
| Body | what precedes the closer; words with an empty body are left out |
| Bodies | >= 20 tokens, counted per language and layout; all figures use only their tokens |

Split variants, computed beside the primary and fixed now: V2 run of a, e, i only; V3 as primary
with empty bodies kept; V4 last unit only.

### Natural, Timm, Naibbe

* Natural: verses of dl/bible/{Latin,Italian,German}.xml from the start, lowercased, letters only.
  Words are poured in order into the word slots of ZL's A (or B) lines, pages kept. The closer
  rule is the same with vowels a, e, i, o, u, y and their accented forms.
* Timm: voynich-research voynich_phase6/data/timm_generated_text.txt, `#` lines skipped, pages of
  29 lines.
* Naibbe: voynich-research voynich_20261028/controls/generated/naibbe_ciphertext.txt, pages of 29
  lines. Nothing is enciphered or deciphered.

### Statistics

* I is the plug-in mutual information in bits; H(closer) is plug-in over the same tokens.
* Null: closers permuted among the analyzed tokens of one page, 200 draws.
* R = (I - mean I_null) / H.
* Breadth: sum over bodies of distinct closers / sum over bodies of the mean distinct in the draws.
* Q_k (k = 2..5): bodies merged greedily into k classes, each merge losing the least
  I(class; closer). Each draw is re-clustered. Q_k = (I_k - mean I_k,null) / (I - mean I_null).
  Variant: classes fixed from the observed data.
* Conditional columns: excess I(closer; X | body). X = next word's first unit or previous word's
  last unit on the same line, closers permuted within (page, body). X = page, closers permuted
  within body. z = (observed - mean) / sd.

### Plants (Latin in ZL lines; 5 seeds each)

* Free: each closer drawn from the overall closer distribution.
* Half: each token keeps its closer with probability .5, else drawn from the overall distribution.
* Class: bodies clustered into 3 classes; each closer drawn from its class's pooled distribution.
* No-class: each body's closer labels mapped by its own random permutation of all closers.
  Reported as the largest Q3 of seeds 0-2.
* Pass: free R < .02, class Q3 >= .8, no-class max Q3 below the lowest natural Q3.
* Call: "partly set by the body" if Voynich R's excess is above the draws and below the lowest
  natural R; "declension-like classes" if Voynich Q3 >= the lowest natural Q3.

### Tolerances

* Tokens, bodies, closers, H: exact to the last printed digit.
* Draw-based values: |T419 - mine| <= 4 sqrt(SE_target^2 + SE_own^2) + half the last printed digit.
  SE_target = SE_own sqrt(own draws / target draws), with the draw count T419's code ran once read.
* SE_own: R, sd(I_null)/sqrt(n)/H. Breadth and Q_k, delta method over the draws. z,
  sqrt((1 + z^2/2)/n). Plants, the draw SE plus the sd across plant seeds, in quadrature.
* A p or share at 0, 1 or the floor: SE from the pooled value,
  sqrt(pbar(1-pbar)/n), pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).
* A value that depends on set or dict order: reported over hash seeds 0-4 and judged by the spread.
* Ranges in F458 (".15-.16") are checked at both ends.

### Deciding rows

Deciding:

* Tokens, bodies, closers and H of every Voynich, natural, Timm and Naibbe row.
* R, breadth and Q3 of those rows, so every range F458 quotes for them.
* Free plant R, class plant Q3, no-class plant Q3, lowest natural R and Q3.
* The controls' pass and the call.

Checked, not deciding: Q2, Q4, Q5, the three conditional columns, the half plant, and the
exploratory T419b2 figures (Miller-Madow R and class share; share carried by the body's last unit).

### Verdict

supported if every deciding value matches and the control outcomes and the call follow. refuted if
one fails, with the concrete case. undecided if a check cannot run. Where my reading differs from
T419's code on a step left open above, I take the code's convention after the blind counts are
pushed, list it in unstated.csv, and judge under it.
