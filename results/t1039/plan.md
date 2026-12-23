# T1039 · Independent recount of Bible markup

[Issue 642](https://github.com/nmoinvaz/voynich-log/issues/642) · [Original issue](https://github.com/nmoinvaz/voynich-log/issues/487) · [T884 plan](../t884/plan.md) · [T884 results](../t884/README.md)

Use the Python standard library only. No imports or execution of the original
readers or statistics. Earlier T866 and T1017 work exposed me to T848 and
T859 parsing, principally the manuscript paths. After committing the synthetic
gate, inspect original source only for missing conventions and record each
omission. Rebuild the required statistics and draws. Use unchanged language
rows from the original control parts as in T884. This scope and the numerical
tolerance were agreed with the coordinator before any count.

## Decision

Supported on exact agreement for both legacy readers' markup counts and all
parsed draw counts, plus absolute error at most 0.0005 on each side of each
single stretch. Refuted on any miss. Undecided if a check cannot run.
Report all discrepancies. Show the initial draw totals as diagnostics.

| Quantity | Original | Parsed |
|---|---:|---:|
| Dutch markup words per reader | 376 | 0 |
| Italian markup words per reader | 72 | 0 |
| T859 permuted supported / 1,900 | 4 | 5 |
| T859 permuted reversed / 1,900 | 4 | 5 |
| T865 shuffled stretch plant / 1,000 | 960 | 963 |
| T848 Dutch B 2 rho | −.3545 | −.3601 |
| T859 Dutch A 2 rho_c | −.0189 | −.0309 |
| T865 Dutch A 3 delta | −.1264 | −.1233 |

## Gate

Before any manuscript or Bible count, commit an XML reader and toy output.
Keep the text of b.book.chapter.verse segments, including nested text and tails,
in source order. Drop non-verse text, comments, attributes and element names.
An empty segment yields no words and must leave the next verse intact.
Include escaped text. On a separate toy, require the naive reading to expose
the tag names in a superscript and after an empty segment. A deliberate leak
of element names must fail. Stop on gate failure. Record input hashes,
per-stretch counts, both aggregate totals and byte-identical replay.
