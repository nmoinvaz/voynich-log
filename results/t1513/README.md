# T1513: recount of T247

## Verdict: supported, under T247's committed code convention

All 42 deciding checks match at printed precision: 40 values (types, P1, rho, efficiency and
alphabet for Voynich, Latin, Timm and the Huffman control, A and B) and the two "refuted" calls.
The control has P1 = 0.0%. The Naibbe and German hybrid rows are taken as printed.

**The call depends on reading P1 as the code and report do, not as the task row words it.**
T247's row defines P1 as the share of types that are a proper prefix of another type. The code and
report count the share that begin with another type. Read as the row words it:

| Text | A | B |
|---|---:|---:|
| Voynich | 14.7% | 12.2% |
| Latin | 16.3% | 17.1% |
| Timm | 15.9% | 15.9% |

Voynich is then below the 20% line in both A and B, so the fixed rule gives "neither", not
"refuted", and Voynich is the least nested of these three texts rather than the most.

## Loader

The committed loader (brace letters kept) reproduces every deciding value, so it is the one judged.
Deleting brace letters matches 31 of 42; those values are in the last value column of checks.csv.

## What ran

From the repository root, Python 3.14, one process at nice 10.
D = ~/Source/voynich-log/dl; T = voynich_phase6/data/timm_generated_text.txt in the research
archive; OUT = an output folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1513_blind.py D T > blind.csv` | 0 |
| `python3.14 -B -s scripts/t1513_recount.py D T OUT` | 0 |
| `python3.14 -B -s scripts/t1513_unstated.py D T OUT` (after the recount, same OUT) | 0 |

The last two ran twice, with PYTHONHASHSEED 0 and 1. values.csv, checks.csv and unstated.csv were
byte-identical. No value depends on set order. T247's script was read but not run.

## Failing checks

No deciding check fails. Two non-deciding rows fail: the calls for A and B with P1 as the task
row words it (checks.csv, "with P1 as the task row words it").

## Blind pass

blind.csv was pushed before T247's code was read. plan.md and the blind pass came after reading
T247's report, row, F245 and the script's docstring, which holds only a usage line. rho already
matched or was within .01 for Voynich. It differed in P1 direction (both readings were counted),
Voynich loci (every locus against paragraph loci), the P3 and alphabet population (types used 3 or
more times against all tokens) and the Huffman source (whole Bible against the first 60,000 words).
Its Latin loader also took in the XML header's `<segmentation>` text, which was a fault of the
recount and not of T247.

After the blind push, the recount was written to follow T247's conventions. It does not import
T247's modules.

## Unstated steps

unstated.csv changes one convention at a time and lists the effect. Changing P1's direction flips
both calls. No other change does. The steps: transliteration (ZL3b-n), Latin word rule, P1
direction, P3 and alphabet population, Voynich loci (paragraph only), glyph units, brace letters,
comma as word break, first alternative reading, Huffman built on the first 60,000 Latin words,
Huffman tie order, Latin sample start, average ranks for ties, and the Timm sample.

## Text slips

- tasks.csv:248 (T247): P1 is worded "proper prefix of another type"; the computed share is types
  that begin with another type. tasks.csv:1514 (T1513) repeats it.
- results/t247.md:3 and tasks.csv:248: "equal token counts" does not hold for Timm. The file has
  10,832 words against 11,194 for A and 22,996 for B, so results/t247.md:10 and :16 are the same
  full text.
- findings.csv:246 (F245): "the code is no more efficient than ordinary text (0.43-0.48 ...)".
  Voynich A's .48 is above every non-Huffman A row (Latin .40, German .44, Naibbe .45, Timm .47).
- results/t247.md:3: "Types used >= 3 times" heads the whole table, but P3 and the alphabet size
  are computed over all tokens.
