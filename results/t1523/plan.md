# T1523 plan: recount of T397 (written before any count)

## Read before this plan

- results/t397/t397.md, results/t395/t395.md, the T397 and T395 rows, F420, F418.
- The quoted docstrings of t395_slot_columns.py and t397_slot_topic.py, printed up to their closing quotes.
- Not read: results/t397/run.log, any t397 or t395 code.

## What is counted

1. Loader. IVTFF, Currier language from the page header `$L`. All locus types, all pages with `$L`.
   Drop `<...>` tags; `<->`, `<~>`, `.` and `,` split words. `[a:b]` takes `a`. Braces are removed and
   their letters kept. A word is kept if it is all a-z.
2. Loader choice by counts only. If (1) does not give T395's conforming tokens and coverage exactly, try
   these switches, alone and combined: split or join at `<->`/`<~>`; split or join at `,`; keep or delete
   braced letters; P loci only; skip fRos; strip odd characters instead of dropping the word. The pick
   uses T395's token counts and coverage only, never a PS value.
3. Units: cth ckh cph cfh, ch, sh, else one letter. Core k t p f cth ckh cph cfh. Mantle ch sh e.
   Crust all others.
4. Slots (from the T395 docstring): with one core, crust* mantle* before it and mantle* crust* after it.
   Without a core, crust* mantle+ crust* gives crust prefix, mantle suffix, crust suffix; a crust-only
   word goes to crust suffix. Anything else does not conform. An empty slot is a value.
5. PS = (MI(slot; page) - mean MI over 20 page-label shuffles) / H(slot). Plug-in, bits, conforming tokens.
6. Labels: core if PS(core) >= 1.5 max(PS crust prefix, PS crust suffix); ends if that max >= 1.5 PS(core);
   else spread. A label holds if ZL A, ZL B, IT A and IT B share it; else undecided.
7. Controls per Voynich cell. Negative: core values shuffled over the cell, |PS(core)| <= .005. Positive:
   on each page, floor(n/2) of the n non-empty cores, picked at random, are set to one core drawn for that
   page from the cell's non-empty core tokens; the label must be "content in the core".
8. First-2 and last-2 units, words of 4+ units. Primary: all kept words. Also reported: conforming only.
9. Languages: dl/bible Latin, Italian, German, whole file, chapters as pages, words are lowercase letter
   runs inside verses, 4+ letters.
10. Timm: voynich-research voynich_phase6/data/timm_generated_text.txt, 29-line pages, same parse.

## Tolerances

- Token counts and coverage: exact to the last printed digit.
- Each PS and first/last value: SE = sd(null MI) / sqrt(20) / H(slot), sd from 200 further shuffles.
  The target draws 20 (docstring), so tolerance = 4 sqrt(2) SE + .0005. The draw count is checked against
  the target code after my counts are committed.
- Control values (one control draw): SE = sd over 40 control draws, each with its own 20 shuffles.
  Tolerance = 4 sqrt(2) SE + .0005.
- Labels, control passes and the verdict: exact.
- No value here is a p or share at 0 or 1.
- My code sorts wherever order matters. Two runs under random hash seeds are compared with cmp.

## Deciding rows

- T395 conforming tokens and coverage for the five slot texts (the population T397 counts).
- Every number in t397.md's two tables, which includes every F420 key number and control value.
- Each cell's label, both control passes per cell, and T397's verdict "undecided".
- F420's ranges are read off those cells and follow them. F420's looser wording ("about twice", "~90-220
  words", "~500") is checked and reported as text, not deciding.

## Verdict rule

supported if every deciding row passes; refuted if one fails, with the concrete case; undecided if a check
cannot run. Where T397's code takes a step this plan leaves open or takes differently, the step goes in
unstated.csv and the numbers are judged under the code's convention.
