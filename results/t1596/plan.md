# T1596 · Plan for the re-audit of T748

Written before any count. No T748 or T744 script, and nothing in
`results/t748/` but its README, has been read. Read so far: that README,
the T744 README, the T748, T744 and T1596 rows, F844, issue #1199 and the
raw layout of the transcription files.

## Inputs

No fetch. Nine cached files in `~/Source/voynich-log/dl/t748_zl/` are
transcriptions. All nine match a sha256 in the T748 record. The hashes are
in `results/t748/sources.md`, not the README, so
`scripts/t1596_hash.py` only tests whether each computed hash occurs there.
None of that file's text was shown or read. `ZL3b-n.txt` and `GC2a-n.txt`
come from `dl/ivtff/`; the record holds no hash for them.

The 1998 witnesses are `interln16e3s`, `text16e4`, `text16e5` and
`text16e6`. The ZL witnesses are versions 1b, 1c, 1r, 2b and 3a.

## Native units

One unit is one character, or one high-byte code (`@nnn;` or `&nnn;`).

| Mark-up | Treatment |
|---|---|
| `.` | ordinary space |
| `,` | doubtful space |
| `<->`, `<~>`, `-`, `=` | break, counted as an ordinary space |
| `<!...>`, `<%>`, `<$>` | dropped |
| `[a:b]` | first choice |
| `{ }` in ZL files | braces dropped, contents kept |
| `{...}` in 1998 files | comment, dropped |
| `!`, `%`, blanks in 1998 files | alignment filler, dropped |
| `*`, `?` | one unit (unreadable) |

A cut holding any comma is a comma. Case is kept.

## Rebuilding T744's sample

The T744 README names a glyph conversion from earlier code, which I do not
read. `scripts/t1596_map.py` derives one from the data: paragraph lines
with the same locus and word count in ZL3b and GC2a, one EM alignment that
lets each v101 glyph stand for zero to four EVA units, and the most
frequent reading of each glyph.

A line is eligible when:

- ZL3b gives it a paragraph locus, and GC2a has the same locus;
- neither text has `<->`, `<~>` or `?`;
- converted GC2a equals ZL3b, glyph for glyph;
- each reader has at least one comma at a boundary both readers cut.

A shared mark is a comma in both at one boundary. ZL commas are every ZL3b
comma on an eligible line.

**Sample gate.** The rebuild must give the T744 report's values: 227 lines,
261 of 278 GC2a marks shared, 59.76 expected, 2,064 GC2a separators, 414
GC2a commas, A 65 lines 75/79 18.81, B 160 lines 184/195 40.03, identical
cuts 109 lines 126/135 30.41. It must also give 379 ZL commas. These are
selection values, so conventions may be corrected to meet them, and each
correction is listed. No comparison with an earlier file is run until the
gate is settled. If it cannot be met, the census is reported on the nearest
sample and the verdict cannot be "supported".

## Matching

The target is the ZL3b line's unit string with all cuts removed. The offset
of a mark is the number of units before it. A witness is one reader in one
file.

| Case | Rule |
|---|---|
| exact match | the target occurs once, as a contiguous run inside one record of that witness |
| ambiguous (A) | it occurs at two or more places, overlapping ones included |
| unmatched (M) | it does not occur |

The search covers the whole file. A search limited to the same folio is
reported beside it, as is a case-folded search.

At an exact match the cut at the same offset is C (comma), P (other cut) or
J (none). A file, a contributor or the 1998 union takes the first of C, P,
J, A, M among its witnesses, as the T748 README states. "Known" is C, P or J.

## Rule

From the T748 row:

- **copied** if at least 90% of shared marks appear first in Claston's file
  and in no earlier ZL-line file;
- **separate** if at least 50% appear in an edition that predates Claston's;
- else **undetermined**.

The 1998 files predate Claston's. No ZL-line file older than 2017 is cached.
I read "appear first" as needing a shown absence in an older ZL-line file,
so a mark missing only from other readers does not count towards "copied".
The README already argues this, so the choice is not blind. The other
reading, absence from every older cached file, is reported beside it.

## Controls

`scripts/t1596_census.py` first runs synthetic lines: an exact match, a
repeated line, a dropped line, a shifted comma, a period in place of a comma
and a join. It stops if any code is wrong. Two runs must be byte-identical.

## Verdict

- **supported:** the gate passes, every F844 number is equal, and the rule
  gives "undetermined";
- **refuted:** a count differs for a stated, concrete case, or the rule gives
  another result;
- **undecided:** a check cannot run.

## Sample result (written before any comparison with an earlier file)

The gate is not met. An exploratory search over v101 readings and line filters, scored
only on the published selection values, found no set that reaches all of them.

The census therefore uses the nearest sample found, in `sample_rule.json`. It adds two
corrections to the plan: v101 `#`, `R` and `Z` are unreadable, and lines with a GC2a high
code are dropped. It gives 227 lines, 261 of 278 shared, 414 GC commas and 379 ZL commas,
and the per-language and identical-cut counts. It misses the separator total (2,056 against
2,064) and, with it, the four expected values (by at most 0.11).

As planned, the verdict cannot be "supported".

To show how far the counts depend on the choice, `near_rules.json` fixes five other near
samples now. Each is counted the same way and reported in `near.csv`.
