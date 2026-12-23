# T1339 plan: independent recount of T403 (#942)

Written before any count. Sources for the blind pass: results/t403/t403.md, the T403 row of tasks.csv and F427.

## Deciding values

The four Voynich rows of results/t403/t403.md (ZL A, ZL B, IT A, IT B), and the call.

| Value | Count | Tolerance |
|---|---:|---|
| One-edit pairs, substitution, insertion, deletion, swaps | 20 | exact |
| Swap share T = swaps / pairs, as printed | 4 | exact fraction within .00005 of the printed value |
| Call "not dyslexic-like": ZL A and B T <= highest plain T (.0139) | 1 | exact fraction comparison |

F427 repeats these numbers (.0080, .0084, .0081, .0086; 6,783 and 5,628) under the same tolerances.

No deciding value is expected to be draw-based. If one is, it matches within
4 sqrt(SE_target^2 + SE_own^2) plus half its last printed digit, SE_target = SE_own sqrt(own / target draws).

Out of scope: Bible, error-planted and Timm rows, and the control. The .0139 bar is taken as printed.

Beside, not deciding: F427's "almost all substitutions and insertions" has no stated threshold.
Report (sub + ins) / pairs.

## Blind default (stated steps, then my choice for each unstated one)

- Language: page header `$L`. "First 10,000 tokens": per transcription and language, file order.
- Text: paragraph (`P`) loci only.
- `.` and `,` split words. `<...>` tags removed. `[a:b]` takes `a`. Braces dropped, letters kept.
- A token with any character outside a-z is dropped and does not count toward 10,000.
- Symbol = one EVA letter. A swap exchanges two adjacent, different letters.
- Base types: count >= 5 among the 10,000. Variant pool: every type in the same 10,000.
- A pair is (base, type) at one edit, ordered, so two base types one edit apart count twice.
- Insertion: the variant is longer than the base. Deletion: shorter.

## Blind sweep

Every combination of: loci all / P; comma split / join; non a-z token drop / keep;
symbols letters / glyphs (cth ckh cph cfh ch sh); variant pool all types / non-base types.
A cell chosen because it matches is labeled fitted.

## Order

1. Commit and push this plan.
2. Count blind, commit and push.
3. Read scripts/t403_dyslexic.py and what it imports, list its conventions as unstated steps, judge under them.
4. Verdict: supported if every deciding value matches and the call follows; refuted if one fails under
   the reviewed conventions, with a concrete case; undecided if a check cannot run.

## Run

Python 3.10.0 standard library, one process, below-normal priority, two runs byte-identical.
Solver built per standing rule at 73d38a1c; this task does not use it.

Data SHA-256: ZL3b-n.txt bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc,
IT2a-n.txt 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5.
