T385 tests three habits of a physician writing recipes. Section codes come from the page headers (`$I=` illustration type: H herbal, P pharma, S stars/recipes, B bath, Z zodiac, A astro, C cosmo, T text; `$L=` Currier language; `$H=` hand).

| # | Habit at the desk | Trace it would leave |
|---|---|---|
| 2 | Recipes written as lists: "take X ana ℥ ii, Y ana ℥ i" | In recipe paragraphs, a short separator word every 2–3 words. The `i` strokes (`in`/`iin`/`iiin`, `ir`/`iir`) act like counts 1–3: free of the stem they sit on, more varied in recipes than in herbal text, and placed next to the separator |
| 3 | Jars labeled with ingredients, named again in the recipes | Pharma-section label words recur in the recipe paragraphs more than in herbal paragraphs, at equal frequency and section size |
| 6 | Code names for dangerous matter (the bath pages are women's medicine) | B one-off words cluster by section and position the way names do, not spread at an even rate per line the way nulls written on the fly would |

**Earlier results that bear on this**
- T160, T161, T365: no stock word opens or closes recipe paragraphs. No word starts more than 5% of a section's paragraphs. Apicius openings do repeat (piper, accipies).
- T040: numeral tables refuted (words too short, order too strict). T002: rollover counts no better than a surrogate. T315/F318: no biliteral message in the `i`/`ii` or `e`/`ee` choices.
- T088: 60.8% of label tokens appear in other pages' paragraphs, against 87.0% of paragraph tokens; labels also include lone glyphs. T094: control-failed (Dioscorides plant names barely more concentrated than matched words). T198, T203: labels vs `o-`.
- T338–T341 and the STRUCTURE.md Open row: B one-offs carry an insertion signature (bridge z 2.9–4.3, page halves disagree). They don't lengthen lines and don't sit at transcription trouble.
- Controls on disk: `dl/apicius` (Latin recipes), `dl/dioscorides`, `dl/pliny`, `dl/bible`. Grep `scripts/` for Macer.

**Method:** AGENTS.md in `~/Source/voynich-research`. Before each test, post its decision rule, positive control and negative control here. Report a control failure before scoring the Voynich. Run both transcriptions (ZL3b-n, IT2a-n). Label anything decided after seeing data exploratory.

**Checkout and files:** worktree `/Users/nathan/Source/voynich-log-t385`, branch `exp/t385-pharmacist`. Write only `scripts/t385_*.py` and `results/t385/`.

**Budget:** 2 processes at `nice -n 10` on this Mac; about 3 hours.

**Push:** commit and push the branch at least every 10 minutes of work. Post progress here at least every 30 minutes. The closing comment gives one table row per test (question, rule, controls, result, verdict) and the commit hash. Leave the issue open.

**Depends on:** T365, T088, T340.
