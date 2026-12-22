# T962 · IVTFF short locus identifiers

**Supported.** Every printed address in the five files round-tripped
through the published index. No short key collided within a file or
pointed to different addresses across files. There were no missing
codes, header mismatches, forbidden destinations or unresolved lookups.

| File | Pages with loci | Printed loci | Foldout loci | fRos loci | Affected |
|---|---:|---:|---:|---:|---:|
| ZL3b | 227 | 5,385 | 1,066 | 160 | 0 |
| IT2a | 225 | 5,215 | 1,062 | 0 | 0 |
| GC2a | 226 | 5,367 | 1,065 | 148 | 0 |
| FG2a | 202 | 4,060 | 388 | 0 | 0 |
| CD2a | 131 | 2,196 | 0 | 0 | 0 |
| All files | 227 distinct | 22,223 | 3,581 | 308 | 0 |

The [summary](summary.csv) gives every failure category. Foldout
counts exclude fRos, reported separately. Partial editions contribute
only the loci they print. The [page table](pages.csv) lists the code
and recovered destination for each page with loci.

## What a short citation preserves

The [census](call.csv) covers 5,386 distinct addresses. Only one
is [absent from ZL3b](outside_zl.csv). IT2a and GC2a both print
`<f89v2.26,!Lf>`, which becomes `<OI026>`. The short form recovers
the page and number. It drops the locator `!`, which Table 8 of the
format uses for text absent from the manuscript. Keep the full
identifier or consult the edition when that distinction matters.
[T840](../t840/README.md) records the IT2a locator exclusion from
a label sample.

This coverage check was added after scoring to explain the one-address
difference. The original summary, page counts, decision and exception
file stayed byte-identical. No real record carried a transcriber suffix.
Its preservation was tested on fixtures only. Repeated addresses across
files do not imply the same reading.

## Checks and replay

The [gate](gate.csv) at 6b22006d preceded the comparison. It verified
[T442 file hashes and numeric counts](inventory.csv) and compared two
parses of [Annex 1](annex.csv) in the archive's
`voynich_20261028/data/IVTFF_format.txt`, document issue 2.0.2.
The parsers used separate regular-expression and whitespace scans of
the same document. They agreed on 227 allowed and 30 excluded rows.
A deliberately shifted page code failed the identity fixture.

The [plan](plan.md) follows section 6.5. The encoder used each active
header's quire and page variables and the printed number padded to
three digits. The decoder used only allowed Annex rows. A second pass
split printed long identifiers at delimiters and checked file positions,
pages, numbers and suffixes against the encoder's inventory. All records
passed, so [exceptions.csv](exceptions.csv) has only its header.
Both stages verified byte for byte.

Run from the branch root. Omit `--verify` to regenerate the chosen
stage. The score always verifies the gate.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t962_gate.py "$REPO" "$DATA" --verify
nice -n 10 python3 -I -B scripts/t962_score.py "$REPO" "$DATA" --verify
```

This synthetic shift must exit nonzero at short ID identity.

```sh
nice -n 10 python3 -I -B scripts/t962_gate.py "$REPO" "$DATA" --mutate=shift
```
