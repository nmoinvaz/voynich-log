# T1404 · Recurrence of zodiac label types

Base `1d972c865d66ad878d458241589d344ac4c116f7`. Use #1007,
results/t193_200.md:50–59, tasks.csv:200 and findings.csv:202.
The rule is T199 and the report is T198. The earlier T1396 review
displayed the T198 function in a shared file. I did not write it.
This first pass is independent but prior exposure limits blinding.
Push this plan before counts. Commit toy fixtures before scoring.
Commit the first counts before reopening the original code or imports.
Use a single reduced-priority process with only the standard library.

## Deciding values

Each page count, band, type count and displayed percentage on lines
54–57 decides. Check inferred hit counts as diagnostics. Each numerator
and denominator on line 59, each listed type and count in order and
all F201 restatements decide. Check the F201 verdict under T199.

| Line | Group | Pages | Tokens per type | Types | On at least three pages |
|---|---|---:|---|---:|---:|
| 54 | Zodiac | 12 | 3–5 | 10 | 70% |
| 55 | Zodiac | 12 | 6+ | 1 | 100% |
| 56 | Other | 44 | 3–5 | 27 | 74% |
| 57 | Other | 44 | 6+ | 5 | 100% |

| Group | At least three pages | At least three tokens | F201 share |
|---|---:|---:|---:|
| Zodiac | 8 | 11 | 73% |
| Other | 25 | 32 | 78% |

| Rank | Type | Count |
|---:|---|---:|
| 1 | otaly | 6 |
| 2 | ar | 5 |
| 3 | otal | 5 |
| 4 | oky | 4 |
| 5 | otar | 4 |
| 6 | okeey | 4 |
| 7 | okal | 4 |
| 8 | okaly | 4 |

## First pass

Read DATA/ivtff/ZL3b-n.txt in transcription order. Match numeric
folio, side and optional panel suffix, and numeric loci of type L*
including the optional locator mark. Keep panel IDs separate. Read
illustration class from the page header. Use $I=Z for zodiac and
other retained label pages for the reference group. Do not restrict by
language. Resolve the first alternative, remove tags and braces while
retaining their contents, split on dots, commas and drawing gaps and
retain only nonempty lowercase alphabetic tokens. Record every selected
locus and its retained word count. Treat a multiword label as multiple
tokens provisionally. Keep each spelling intact and count plain strings
without interpreting words.

Count tokens separately by group, spelling and page. Count pages with
retained labels, including pages contributing only rare types. Pool a
type's occurrences within its group, including repeats on one page.
Count that page once for coverage. Keep types seen at least three times,
split by token count into 3–5 and 6+, and count how many occur on three
or more distinct pages. Divide by the number of types in the band.
Pool the hit counts and type counts for the overall proportions. Rank
zodiac types by decreasing count with first occurrence breaking ties.

After the blind commit inspect the source, recover omitted conventions,
record each change and effect in unstated.csv, and independently rebuild
the reviewed counts. Also report deletion of letters within braces
beside retention. Use the loader that generated the logged values if
only that reading reproduces them. Keep any other changed parsing
steps separate from the brace comparison.

## Rule and tolerances

Require identical integers, strings, ranks, bands and calls. Compare
shares to the last printed digit (nearest whole percent, half a
percentage point, matching the original tie convention). The threshold
uses unrounded fractions. F201 is refuted if the zodiac share fails
to reach twice the other-label share. Check both bands as well as
the pooled comparison. Note any ceiling imposed by this rule, without
changing it or claiming absence of a meaning.

No draws are specified. Deterministic 100% shares receive no simulation
allowance. If source review identifies a simulated value, use the actual
draw count. Add 4 hypot(SE_target, SE_own) to half the final printed unit,
taking SE_target = SE_own sqrt(n_own / n_target) if unreported.
For a mean use draw SD / sqrt(n), for a share or tail sqrt(p(1-p)/n).
If either estimate is 0, 1 or 1/(n+1), use pbar = (target hits + own hits
+ 1)/(target draws + own draws + 2) in both binomial SEs.

Support the recount if every deciding value and call agrees under the
reviewed convention. Refute on a deciding mismatch with a concrete
case. Report undecided if any required check cannot run. Save each
comparison with a source line in checks.csv. Require passing fixtures,
rejected mutations and byte-identical reruns.
