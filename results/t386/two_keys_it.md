## T386 test 7: A and B as one language under two keys (IT2a-n.txt)

Token-mass overlap of word forms, 1600 tokens per side. Map search: single-glyph reassignments (many-to-one) and swaps, from identity, frequency rank and 2 random permutations; glyphs with < 20 tokens fixed.

| Pair | Identity overlap | Best mapped overlap | Ceiling | Gap fraction g |
|---|---:|---:|---:|---:|
| Pliny 20-23 vs 24-27 re-keyed (seed 0) | 0.007 | 0.366 | 0.366 | 1.00 |
| Pliny 20-23 vs 24-27 re-keyed (seed 1) | 0.007 | 0.366 | 0.366 | 1.00 |
| Pliny 20-23 vs 24-27 re-keyed (seed 2) | 0.013 | 0.366 | 0.366 | 1.00 |
| Herbal A half vs half, part 2 re-keyed | 0.016 | 0.489 | 0.487 | 1.00 |
| Latin Bible vs Italian Bible (negative) | 0.041 | 0.104 | 0.382 | 0.18 |
| Latin Bible vs German Bible (negative) | 0.016 | 0.096 | 0.398 | 0.21 |
| Herbal A vs herbal B, draw 1 (A->B; permutation only 0.285; same-language lift +0.009) | 0.281 | 0.290 | 0.497 | -0.00 |
| map: ckh->cth, cth->d, k->t, p->l, t->k | | | | |
| Herbal A vs herbal B, draw 2 (B->A; permutation only 0.271; same-language lift +0.003) | 0.266 | 0.278 | 0.492 | 0.04 |
| map: f->k, k->t, p->d, sh->ch, t->k | | | | |
| Herbal A vs herbal B, draw 3 (A->B; permutation only 0.289; same-language lift +0.008) | 0.286 | 0.298 | 0.493 | 0.02 |
| map: ckh->k, cth->d, m->r, p->k | | | | |

- Controls: both re-keyed texts must recover g >= .8; Latin to Italian and German must stay g <= .4: pass
- Rule, fixed before the run: Voynich g (mean over draws, after subtracting the search's lift on same-language pairs) >= .6 supported, <= .3 refuted, else undecided; both transcriptions.
- Verdict: refuted: no glyph map brings A much closer to B (mean g 0.02)
