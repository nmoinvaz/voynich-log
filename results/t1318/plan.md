# T1318 plan: recount of T369 (issue 921)

Fixed before any count.

## Disclosure

While locating the task rows I also printed the tasks.csv rows of T362 to T368, which the
issue does not allow before the counts. Only rows were shown, no code, report or output.
T368's row says the split is "as T362/T367" and T362/T367's rows say "blind EM split,
top 40 parts per side". The primary reading below is therefore not fully blind to that.
The last-glyph readings use nothing from those rows.

## Parse (ZL3b, dl/ivtff/ZL3b-n.txt)

1. Page = `<fN...>` header line; its `$L` value (A or B) gives the section. Others skipped.
2. Paragraph loci only (locus type starting with P). One locus is one line.
3. Remove `<!...>` comments and `<%>`, `<$>`, `<~>`; `<->` is a word break.
4. `[x:y...]` takes the first reading; braces are removed; `'` is removed.
5. `.` and `,` both break words.
6. A word containing anything but a-z is unreadable. It is dropped and breaks the pair.
7. Neighbor pairs are adjacent words on one line.

## Endings

- Primary (`em`): my own blind split per section. A word is beginning + ending, both
  non-empty (a one-glyph word is all ending). EM on P(word) = sum over cuts of
  p(beginning) q(ending), token weighted, uniform start, 50 passes. Each word takes its most
  probable cut. Parts outside the 40 commonest on their side are lumped as one symbol.
- Secondary: `last1` and `last2`, the ending is the last 1 or 2 EVA letters, the beginning is
  the rest.

## Values

- Pairs dropped: share of neighbor pairs whose words are identical or one EVA-letter edit apart.
- Within-word link: mutual information (bits) of beginning and ending over word tokens.
- End-end link: mutual information of the two endings over the kept pairs.
- Excess = real value minus the mean over 200 shuffles of the partner (the ending for the
  within-word link, the second ending for the end-end link).
- Shuffle is within section (global) or within page (page). R = end excess / within excess.
- Seeds 1318 + fixed offsets.

## Deciding rows and tolerances

| Row | Filed | Tolerance |
|---|---|---|
| pairs dropped A, B | 6.3%, 4.8% | equal after rounding to 0.1% |
| R page A, B | .049, .048 | 3 SE + .0005 (rounding of the filed value) |
| R global A, B | .069, .057 | 3 SE + .0005 |

SE of R = |R| sqrt((s_e^2/200)/X_e^2 + (s_w^2/200)/X_w^2), where s is the standard deviation
of the 200 shuffled values and X the excess, from my own draws.

Non-deciding: the labels (A undecided, B copy-driven) recomputed from my Voynich R with the
filed natural minima and generator maxima. Natural text and generator rows are not recounted.

## Rule

Supported if every deciding row passes, refuted if one fails under the reviewed code's
convention with a concrete case, undecided if a check cannot run. Steps T369 leaves unstated
are judged under the reviewed code's convention, read only after the blind pass is pushed.
