# T1513 plan: recount of T247

## Read before the counts
The issue, results/t247.md, T247's row, F245, and the docstring of scripts/t247_huffman.py.
The docstring holds only a usage line. No other T247 code or output is read before the blind counts
are pushed.

## Blind pass (natural readings)
1. Voynich: dl/ivtff/ZL3b-n.txt. Pages with $L=A or $L=B, every locus. Drop comments and markup
   tags. [a:b] reads a. Braces are removed and their letters kept (committed loader); deletion of
   the letters is also reported. Split at ".", "," and drawing breaks. Drop words holding "?" or
   any character outside a-z. Lowercase.
2. Glyph units: EVA letters, with cth, ckh, cph, cfh, ch and sh as single units.
3. N = token count of A (or B), before any type filter.
4. Latin: dl/bible/Latin.xml, verse text, runs of letters, lowercased. First N words.
5. Timm: lines not starting with "#", split at spaces. First N words, or all if fewer.
6. Huffman: 20-ary Huffman code on the word counts of the whole Latin Bible, ties by first
   occurrence. Encode the first N Latin words.
7. Kept types: used 3 or more times.
8. P1: share of kept types that are a proper prefix (in units) of another kept type. The share
   that begin with another kept type is reported too, since the two files word it differently.
9. P2: Spearman rho (average ranks) of unit length against log count over kept types.
10. P3: entropy (bits) of the kept types' counts / (token-weighted mean length of those tokens
    x log2 K), K = distinct units among the kept types.
11. Naibbe and German hybrid rows are taken as printed, not recounted.

## Tolerances
No value is draw-based. Type counts and alphabet sizes: exact. P1: equal at one decimal (percent).
rho and efficiency: equal at two decimals. Ranges quoted in F245 follow from the rows.

## Deciding rows
Types, P1, rho, efficiency and alphabet size for Voynich A and B, Latin A and B, Timm A and B, and
the Huffman control A and B (40 values), plus the two calls. Naibbe and German rows do not decide.

## Decision rule
supported: every deciding value matches, the control has P1 = 0 and the call follows (refuted when
P1 >= 20% in both A and B; Huffman-like when P1 <= control + 5 points and rho <= -0.5 in both).
refuted: a deciding value fails, with the concrete case. undecided: a check cannot run.

After the blind counts are pushed, T247's code is read for its conventions. Steps it settles
differently are listed in unstated.csv, and the verdict is judged under its convention. If the
logged values need the loader as it ran when logged, that loader is judged and the committed
loader's values are reported beside it.
